import json
import logging
from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
from fastmcp import Client

from mcp_server_steam import __version__
from mcp_server_steam.config import settings
from mcp_server_steam.server import mcp
from mcp_server_steam.steam_client import SteamAPIClient, SteamAPIError, SteamNotFoundError


@pytest.fixture(autouse=True)
def _dummy_api_key(monkeypatch):
    monkeypatch.setattr(settings, "steam_api_key", "TEST_SECRET_KEY_1234567890ABCDEF")


@pytest.mark.asyncio
async def test_server_metadata_and_resources():
    assert mcp.version == __version__
    async with Client(mcp) as client:
        tools = await client.list_tools()
        resources = await client.list_resources()
        assert len(tools) == 18
        assert len(resources) == 2

        cfg_res = await client.read_resource("steam://config")
        cfg = json.loads(cfg_res[0].text)
        assert cfg["version"] == __version__
        assert cfg["itad_enabled"] is False


@pytest.mark.asyncio
async def test_get_friends_list_uses_v0001_and_friendslist_key():
    mock_get = AsyncMock(return_value={"friendslist": {"friends": [{"steamid": "111"}]}})
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool("get_friends_list", {"steam_id": "76561198000000000"})
            assert res.data == [{"steamid": "111"}]
            assert mock_get.call_args.kwargs.get("version") == "v0001"


@pytest.mark.asyncio
async def test_get_steam_level_uses_v0001():
    mock_get = AsyncMock(return_value={"response": {"player_level": 25}})
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool("get_steam_level", {"steam_id": "76561198000000000"})
            assert res.data == {"player_level": 25}
            assert mock_get.call_args.kwargs.get("version") == "v0001"


@pytest.mark.asyncio
async def test_get_player_achievements_parses_playerstats():
    mock_get = AsyncMock(
        return_value={"playerstats": {"achievements": [{"apiname": "PLAY_CS2", "achieved": 1}]}}
    )
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool(
                "get_player_achievements", {"steam_id": "76561198000000000", "app_id": 730}
            )
            assert res.data == [{"apiname": "PLAY_CS2", "achieved": 1}]


@pytest.mark.asyncio
async def test_get_game_schema_parses_game_key():
    schema = {"gameName": "Counter-Strike 2", "availableGameStats": {"achievements": []}}
    mock_get = AsyncMock(return_value={"game": schema})
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool("get_game_schema", {"app_id": 730})
            assert res.data == schema


@pytest.mark.asyncio
async def test_get_workshop_item_details_indexed_params():
    mock_get = AsyncMock(
        return_value={"response": {"publishedfiledetails": [{"publishedfileid": "100"}]}}
    )
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool(
                "get_workshop_item_details", {"published_file_ids": ["100", "200"]}
            )
            assert res.data == [{"publishedfileid": "100"}]
            params = mock_get.call_args.kwargs["params"]
            assert params["publishedfileids[0]"] == "100"
            assert params["publishedfileids[1]"] == "200"


@pytest.mark.asyncio
async def test_get_user_reviews_uses_iuserreviewsservice():
    mock_get = AsyncMock(
        return_value={"response": {"reviews": [{"recommendationid": "1", "review": "great"}]}}
    )
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool(
                "get_user_reviews", {"app_id": 730, "review_type": "positive", "count": 5}
            )
            assert res.data == [{"recommendationid": "1", "review": "great"}]
            args = mock_get.call_args.args
            kwargs = mock_get.call_args.kwargs
            assert args[:2] == ("IUserReviewsService", "GetAppReviews")
            assert kwargs.get("version") == "v1"
            payload = json.loads(kwargs["params"]["input_json"])
            assert payload == {"appid": 730, "review_type": 1, "num_per_page": 5}


@pytest.mark.asyncio
async def test_get_player_bans_parses_top_level_players():
    mock_get = AsyncMock(return_value={"players": [{"SteamId": "76561198000000000", "VACBanned": False}]})
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            res = await client.call_tool("get_player_bans", {"steam_ids": ["76561198000000000"]})
            assert res.data == [{"SteamId": "76561198000000000", "VACBanned": False}]


@pytest.mark.asyncio
async def test_resolve_vanity_url_raises_on_steam_failure_code_42():
    mock_get = AsyncMock(return_value={"response": {"success": 42, "message": "No match"}})
    with patch("mcp_server_steam.steam_client.SteamAPIClient.get", new=mock_get):
        async with Client(mcp) as client:
            with pytest.raises(Exception, match="Could not resolve vanity URL"):
                await client.call_tool("resolve_vanity_url", {"vanity_url": "nonexistent_user"})


@pytest.mark.asyncio
async def test_store_tools_do_not_double_enter_http_client():
    fake_resp = MagicMock()
    fake_resp.raise_for_status = MagicMock()
    fake_resp.json = MagicMock(return_value={"730": {"success": True, "data": {"name": "CS2"}}})

    fake_http = AsyncMock()
    fake_http.get = AsyncMock(return_value=fake_resp)
    fake_http.__aenter__ = AsyncMock(side_effect=AssertionError("client._client must not be re-entered"))

    with patch("httpx.AsyncClient", return_value=fake_http):
        async with Client(mcp) as client:
            res = await client.call_tool("get_game_details", {"app_ids": [730]})
            assert res.data == [{"name": "CS2"}]


@pytest.mark.asyncio
async def test_steam_client_error_does_not_leak_api_key():
    assert logging.getLogger("httpx").level >= logging.WARNING

    secret = settings.steam_api_key
    assert secret is not None
    req = httpx.Request("GET", f"https://api.steampowered.com/ISteamUser/Test/v0001/?key={secret}")
    resp = httpx.Response(404, request=req)

    fake_http = AsyncMock()
    fake_http.get = AsyncMock(return_value=resp)

    with patch("httpx.AsyncClient", return_value=fake_http):
        async with SteamAPIClient() as client:
            with pytest.raises((SteamNotFoundError, SteamAPIError)) as exc_info:
                await client.get("ISteamUser", "Test", version="v0001")
            assert secret not in str(exc_info.value)
