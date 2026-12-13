import json
from unittest.mock import patch

import httpx
import pytest
from fastmcp import Client

from mcp_server_steam.config import settings
from mcp_server_steam.server import mcp


@pytest.fixture(autouse=True)
def _api_keys(monkeypatch):
    monkeypatch.setattr(settings, "steam_api_key", "TEST_SECRET_KEY_1234567890ABCDEF")
    monkeypatch.setattr(settings, "itad_api_key", "TEST_ITAD_KEY_1234567890ABCDEF")
    monkeypatch.setattr(settings, "steam_user_id", "76561198000000000")


def _mock_steam(*, wishlist=None, names=None):
    async def fake_get(_self, interface, method, **_kwargs):
        if (interface, method) == ("IWishlistService", "GetWishlist"):
            return {"response": {"items": wishlist or []}}
        if (interface, method) == ("IStoreBrowseService", "GetItems"):
            return {
                "response": {
                    "store_items": [{"appid": a, "name": n} for a, n in (names or {}).items()]
                }
            }
        raise AssertionError(f"unexpected call: {interface}/{method}")

    return fake_get


_RealAsyncClient = httpx.AsyncClient


def _mock_itad(handler):
    transport = httpx.MockTransport(handler)
    return lambda **kw: _RealAsyncClient(transport=transport, **kw)


@pytest.mark.asyncio
async def test_get_wishlist_deals_returns_discounted_and_lowest():
    wishlist = [{"appid": 10}, {"appid": 20}, {"appid": 30}]
    names = {10: "Game A", 20: "Game B", 30: "Game C"}

    def itad(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        body = json.loads(request.content) if request.content else []
        assert "key=TEST_ITAD_KEY" in str(request.url)
        if path == "/lookup/id/shop/61/v1":
            assert body == ["app/10", "app/20", "app/30"]
            return httpx.Response(200, json={"app/10": "id-a", "app/20": "id-b", "app/30": None})
        if path == "/games/overview/v2":
            assert sorted(body) == ["id-a", "id-b"]
            return httpx.Response(200, json={
                "prices": [
                    {
                        "id": "id-a",
                        "current": {
                            "shop": {"id": 61, "name": "Steam"},
                            "price": {"amount": 5000, "currency": "KRW"},
                            "regular": {"amount": 10000, "currency": "KRW"},
                            "cut": 50,
                            "url": "https://itad.link/a",
                        },
                        "lowest": {
                            "shop": {"id": 61, "name": "Steam"},
                            "price": {"amount": 4000, "currency": "KRW"},
                            "cut": 60,
                        },
                    },
                    {
                        "id": "id-b",
                        "current": {
                            "shop": {"id": 61, "name": "Steam"},
                            "price": {"amount": 20000, "currency": "KRW"},
                            "regular": {"amount": 20000, "currency": "KRW"},
                            "cut": 0,
                            "url": "https://itad.link/b",
                        },
                        "lowest": {
                            "shop": {"id": 35, "name": "GOG"},
                            "price": {"amount": 9000, "currency": "KRW"},
                            "cut": 55,
                        },
                    },
                ]
            })
        raise AssertionError(f"unexpected ITAD path: {path}")

    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=_mock_steam(wishlist=wishlist, names=names)), \
         patch("httpx.AsyncClient", new=_mock_itad(itad)):
        async with Client(mcp) as client:
            res = await client.call_tool("get_wishlist_deals", {"country": "KR"})
            data = res.data
            assert data["total_wishlist"] == 3
            assert data["unmatched_app_ids"] == [30]
            assert [d["appid"] for d in data["deals"]] == [10]
            deal = data["deals"][0]
            assert deal["name"] == "Game A"
            assert deal["current_price"] == 5000
            assert deal["cut"] == 50
            assert deal["lowest_price"] == 4000
            assert data["not_discounted"][0]["appid"] == 20


@pytest.mark.asyncio
async def test_get_wishlist_deals_requires_itad_key(monkeypatch):
    monkeypatch.setattr(settings, "itad_api_key", None)
    async with Client(mcp) as client:
        with pytest.raises(Exception, match="ITAD_API_KEY"):
            await client.call_tool("get_wishlist_deals", {})


@pytest.mark.asyncio
async def test_get_wishlist_deals_requires_steam_user_id(monkeypatch):
    monkeypatch.setattr(settings, "steam_user_id", None)
    async with Client(mcp) as client:
        with pytest.raises(Exception, match="steam_id"):
            await client.call_tool("get_wishlist_deals", {})


@pytest.mark.asyncio
async def test_get_game_deals_maps_apps_and_formats_prices():
    def itad(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/lookup/id/shop/61/v1":
            return httpx.Response(200, json={"app/730": "id-cs2", "app/999": None})
        if path == "/games/overview/v2":
            return httpx.Response(200, json={"prices": [
                {
                    "id": "id-cs2",
                    "current": {
                        "shop": {"id": 61, "name": "Steam"},
                        "price": {"amount": 9.99, "currency": "USD"},
                        "regular": {"amount": 19.99, "currency": "USD"},
                        "cut": 50,
                        "url": "https://itad.link/c",
                    },
                    "lowest": {
                        "shop": {"id": 35, "name": "GOG"},
                        "price": {"amount": 7.99, "currency": "USD"},
                        "cut": 60,
                    },
                },
            ]})
        raise AssertionError(f"unexpected ITAD path: {path}")

    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=_mock_steam(names={730: "Counter-Strike 2"})), \
         patch("httpx.AsyncClient", new=_mock_itad(itad)):
        async with Client(mcp) as client:
            res = await client.call_tool("get_game_deals", {"app_ids": [730, 999], "country": "US"})
            data = res.data
            assert data["unmatched_app_ids"] == [999]
            assert len(data["deals"]) == 1
            deal = data["deals"][0]
            assert deal["appid"] == 730
            assert deal["title"] == "Counter-Strike 2"
            assert deal["current"]["shop"] == "Steam"
            assert deal["current"]["price"] == 9.99
            assert deal["lowest"]["price"] == 7.99


@pytest.mark.asyncio
async def test_get_game_deals_validates_limit():
    async with Client(mcp) as client:
        with pytest.raises(Exception, match="최대"):
            await client.call_tool("get_game_deals", {"app_ids": list(range(1, 202))})


@pytest.mark.asyncio
async def test_itad_key_never_leaks_in_error():
    def itad(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="boom", request=request)

    with patch("httpx.AsyncClient", new=_mock_itad(itad)):
        async with Client(mcp) as client:
            with pytest.raises(Exception) as exc_info:
                await client.call_tool("get_game_deals", {"app_ids": [730]})
            assert "TEST_ITAD_KEY" not in str(exc_info.value)


@pytest.mark.asyncio
async def test_steam_tools_work_without_itad_key(monkeypatch):
    monkeypatch.setattr(settings, "itad_api_key", None)
    async with Client(mcp) as client:
        cfg = json.loads((await client.read_resource("steam://config"))[0].text)
        assert cfg["itad_enabled"] is False
