"""Steam API client with error handling and rate limiting."""

import asyncio
import logging
import time
from typing import Any

import httpx

from mcp_server_steam.config import settings

logger = logging.getLogger(__name__)


# Custom exceptions
class SteamAPIError(Exception):
    """Base exception for Steam API errors."""
    pass


class SteamRateLimitError(SteamAPIError):
    """Raised when Steam API rate limit is exceeded."""
    pass


class SteamAuthError(SteamAPIError):
    """Raised when API key is invalid or missing."""
    pass


class SteamNotFoundError(SteamAPIError):
    """Raised when requested resource is not found."""
    pass


class RateLimiter:
    """Token bucket rate limiter for Steam API requests."""

    def __init__(self, rate: int = 100, per: float = 60.0):
        """
        Args:
            rate: Number of requests allowed
            per: Time period in seconds
        """
        self.rate = rate
        self.per = per
        self.allowance = rate
        self.last_check = time.time()

    async def acquire(self) -> None:
        """Acquire permission to make a request."""
        await asyncio.sleep(0)  # Yield to event loop

        current = time.time()
        elapsed = current - self.last_check
        self.last_check = current

        self.allowance += elapsed * (self.rate / self.per)

        if self.allowance > self.rate:
            self.allowance = self.rate

        if self.allowance < 1:
            sleep_time = self.per * (1 - self.allowance) / self.rate
            logger.warning(f"Rate limit reached, sleeping for {sleep_time:.2f}s")
            await asyncio.sleep(sleep_time)
            self.allowance = 0
        else:
            self.allowance -= 1


# Global rate limiter
rate_limiter = RateLimiter(rate=100, per=60)


class SteamAPIClient:
    """Async HTTP client for Steam Web API with built-in error handling."""

    def __init__(self):
        self.base_url = settings.steam_api_base_url
        self.api_key = settings.steam_api_key
        self.timeout = settings.request_timeout
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        """Initialize async HTTP client."""
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=self.timeout,
            limits=httpx.Limits(
                max_keepalive_connections=20,
                max_connections=100
            )
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Close async HTTP client."""
        if self._client:
            await self._client.aclose()

    async def get(
        self,
        interface: str,
        method: str,
        version: str = "v0002",
        params: dict[str, Any] | None = None,
        bypass_base_url: bool = False
    ) -> dict[str, Any]:
        """
        Make a GET request to Steam Web API.

        Args:
            interface: API interface name (e.g., ISteamUser)
            method: API method name (e.g., GetPlayerSummaries)
            version: API version (default: v0002)
            params: Query parameters (steamid, appid, etc.)
            bypass_base_url: If True, don't prepend base_url to the request

        Returns:
            JSON response as dictionary

        Raises:
            httpx.HTTPError: For HTTP errors
            ValueError: For invalid responses
        """
        # Acquire rate limit
        await rate_limiter.acquire()

        if params is None:
            params = {}

        # Always include API key
        params["key"] = self.api_key

        url = f"/{interface}/{method}/{version}/"

        if bypass_base_url:
            # For special endpoints that don't follow standard pattern
            full_url = url
        else:
            full_url = url

        if self._client is None:
            raise RuntimeError("SteamAPIClient must be used within an async context manager")

        try:
            response = await self._client.get(full_url, params=params)
            response.raise_for_status()

            data = response.json()

            # Check for Steam API errors
            if "error" in data:
                logger.error("Steam API error: %s", data["error"])
                raise SteamAPIError(data["error"])

            return data

        except httpx.HTTPStatusError as e:
            status_code = e.response.status_code
            logger.error("HTTP error: %s on %s", status_code, full_url)
            if status_code == 403:
                raise SteamAuthError("Invalid Steam API key") from None
            if status_code == 404:
                raise SteamNotFoundError(f"Steam API endpoint or resource not found: {full_url}") from None
            if status_code == 429:
                raise SteamRateLimitError("Steam API rate limit exceeded") from None
            raise SteamAPIError(f"Steam API HTTP error {status_code} on {full_url}") from None
        except httpx.RequestError as e:
            logger.error("Request error (%s) on %s", type(e).__name__, full_url)
            raise SteamAPIError(f"Request failed ({type(e).__name__}) on {full_url}") from None
        except SteamAPIError:
            raise
        except Exception as e:
            logger.error("Unexpected error (%s) on %s", type(e).__name__, full_url)
            raise SteamAPIError(f"Unexpected error ({type(e).__name__})") from None


class ITADAPIError(Exception):
    """Raised for IsThereAnyDeal API failures."""


class ITADClient:
    """IsThereAnyDeal client. Price/deal data is optional, so errors never affect Steam tools."""

    BASE_URL = "https://api.isthereanydeal.com"
    STEAM_SHOP_ID = 61
    MAX_BATCH = 200

    def __init__(self):
        if not settings.itad_api_key:
            raise ITADAPIError(
                "ITAD_API_KEY is not set. Price and deal tools need an IsThereAnyDeal API key "
                "(https://isthereanydeal.com/apps)."
            )
        self.api_key = settings.itad_api_key
        self._client: httpx.AsyncClient | None = None

    async def __aenter__(self):
        self._client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            timeout=settings.request_timeout,
        )
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._client:
            await self._client.aclose()

    async def _request(self, method: str, path: str, *, params=None, json_body=None) -> Any:
        if self._client is None:
            raise RuntimeError("ITADClient must be used within an async context manager")

        try:
            response = await self._client.request(
                method,
                path,
                # ITAD authenticates with the key as a query parameter
                params={"key": self.api_key, **(params or {})},
                json=json_body,
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            # The request URL carries the API key, so never surface it in messages
            logger.error("ITAD HTTP error: %s on %s", e.response.status_code, path)
            if e.response.status_code in (401, 403):
                raise ITADAPIError("IsThereAnyDeal rejected the API key") from None
            if e.response.status_code == 429:
                raise ITADAPIError("IsThereAnyDeal rate limit exceeded") from None
            raise ITADAPIError(f"IsThereAnyDeal request failed: HTTP {e.response.status_code}") from None
        except httpx.RequestError as e:
            logger.error("ITAD request error (%s) on %s", type(e).__name__, path)
            raise ITADAPIError(f"IsThereAnyDeal request failed ({type(e).__name__})") from None
        except ValueError as e:
            logger.error("ITAD response error (%s) on %s", type(e).__name__, path)
            raise ITADAPIError("IsThereAnyDeal returned an invalid response") from None

    async def map_steam_apps(self, app_ids: list[int]) -> dict[int, str]:
        """Map Steam App IDs to ITAD game IDs. Unmapped apps are omitted from the result."""
        result: dict[int, str] = {}
        for start in range(0, len(app_ids), self.MAX_BATCH):
            chunk = app_ids[start:start + self.MAX_BATCH]
            data = await self._request(
                "POST", f"/lookup/id/shop/{self.STEAM_SHOP_ID}/v1",
                json_body=[f"app/{app_id}" for app_id in chunk],
            )
            for app_id in chunk:
                game_id = data.get(f"app/{app_id}")
                if game_id:
                    result[app_id] = game_id
        return result

    async def get_overview(self, game_ids: list[str], country: str) -> dict[str, dict[str, Any]]:
        """Fetch current best price and historical low per game, keyed by game ID."""
        overviews: dict[str, dict[str, Any]] = {}
        for start in range(0, len(game_ids), self.MAX_BATCH):
            chunk = game_ids[start:start + self.MAX_BATCH]
            data = await self._request(
                "POST", "/games/overview/v2", params={"country": country}, json_body=chunk,
            )
            for price in data.get("prices", []):
                overviews[price["id"]] = price
        return overviews
