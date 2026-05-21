import asyncio
from typing import Any, Dict, List, Optional

import httpx

DEXSCREENER_PROFILES_URL = "https://api.dexscreener.com/token-profiles/latest/v1"
DEXSCREENER_TOKEN_URL = "https://api.dexscreener.com/latest/dex/tokens/{token_address}"
MAX_CONCURRENT_REQUESTS = 6


async def fetch_all_tokens() -> List[Dict[str, Any]]:
    profiles = await fetch_token_profiles()
    if not profiles:
        return []

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
    async with httpx.AsyncClient(timeout=20.0) as client:
        tasks = [
            _fetch_and_build_token(client, semaphore, profile)
            for profile in profiles
            if profile.get("tokenAddress")
        ]
        tokens = await asyncio.gather(*tasks)

    return [token for token in tokens if token is not None]


async def fetch_token_profiles() -> List[Dict[str, Any]]:
    async with httpx.AsyncClient(timeout=20.0) as client:
        payload = await _get_json(client, DEXSCREENER_PROFILES_URL)
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
    return []


async def _fetch_and_build_token(
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    profile: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    token_address = profile.get("tokenAddress")
    if not token_address:
        return None

    async with semaphore:
        data = await fetch_pair_data(client, token_address)
    if not data:
        return None

    return {
        "source": "dexscreener",
        "profile": profile,
        "pair_data": data,
        "token_address": token_address,
    }


async def fetch_pair_data(client: httpx.AsyncClient, token_address: str) -> Optional[Dict[str, Any]]:
    url = DEXSCREENER_TOKEN_URL.format(token_address=token_address)
    try:
        response = await client.get(url)
        response.raise_for_status()
        json_data = response.json()
        if not isinstance(json_data, dict) or not json_data.get("pairs"):
            return None
        return json_data
    except Exception as exc:
        print(f"Dexscreener pair fetch failed for {token_address}: {exc}")
        return None


async def _get_json(client: httpx.AsyncClient, url: str) -> Any:
    try:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        print(f"API fetch failed for {url}: {exc}")
        return None
