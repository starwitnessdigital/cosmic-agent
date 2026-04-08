"""HTTP client for the Star Witness API."""

import os
import httpx

BASE_URL = os.environ.get(
    "STAR_WITNESS_BASE_URL",
    "https://star-witness-api-production.up.railway.app",
)
_TIMEOUT = 30.0


def _api_key() -> str:
    key = os.environ.get("STAR_WITNESS_API_KEY", "")
    if not key:
        raise ValueError(
            "STAR_WITNESS_API_KEY environment variable is not set. "
            "Set it in your .env file or export it before running."
        )
    return key


async def api_get(path: str, params: dict | None = None) -> dict:
    """Authenticated GET request to the Star Witness API."""
    clean_params = {k: v for k, v in (params or {}).items() if v is not None}
    async with httpx.AsyncClient(
        base_url=BASE_URL,
        headers={"X-API-Key": _api_key()},
        timeout=_TIMEOUT,
    ) as client:
        response = await client.get(path, params=clean_params)
        response.raise_for_status()
        return response.json()
