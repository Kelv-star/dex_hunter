import asyncio
from typing import Any, Dict, List, Optional

import aiohttp

DEXSCREENER_PROFILES_URL = "https://api.dexscreener.com/token-profiles/latest/v1"
DEXSCREENER_TOKEN_URL = "https://api.dexscreener.com/latest/dex/tokens/{token_address}"
MAX_CONCURRENT_REQUESTS = 6


async def fetch_all_tokens() -> List[Dict[str, Any]]:
    profiles = await fetch_token_profiles()
    if not profiles:
        return []

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
    timeout = aiohttp.ClientTimeout(total=20.0)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        tasks = [
            _fetch_and_build_token(session, semaphore, profile)
            for profile in profiles
            if profile.get("tokenAddress")
        ]
        tokens = await asyncio.gather(*tasks)

    return [token for token in tokens if token is not None]


async def fetch_token_profiles() -> List[Dict[str, Any]]:
    timeout = aiohttp.ClientTimeout(total=20.0)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        payload = await _get_json(session, DEXSCREENER_PROFILES_URL)
        if isinstance(payload, list):
            return [item for item in payload if isinstance(item, dict)]
    return []


async def _fetch_and_build_token(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    profile: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    token_address = profile.get("tokenAddress")
    if not token_address:
        return None

    async with semaphore:
        data = await fetch_pair_data(session, token_address)
    if not data:
        return None

    return {
        "source": "dexscreener",
        "profile": profile,
        "pair_data": data,
        "token_address": token_address,
    }


async def fetch_pair_data(session: aiohttp.ClientSession, token_address: str) -> Optional[Dict[str, Any]]:
    url = DEXSCREENER_TOKEN_URL.format(token_address=token_address)
    try:
        async with session.get(url) as response:
            response.raise_for_status()
            json_data = await response.json()
            if not isinstance(json_data, dict) or not json_data.get("pairs"):
                return None
            return json_data
    except Exception as exc:
        print(f"Dexscreener pair fetch failed for {token_address}: {exc}")
        return None


async def _get_json(session: aiohttp.ClientSession, url: str) -> Any:
    try:
        async with session.get(url) as response:
            response.raise_for_status()
            return await response.json()
    except Exception as exc:
        print(f"API fetch failed for {url}: {exc}")
        return None
