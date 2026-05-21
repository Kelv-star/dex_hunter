import httpx
from typing import List, Dict, Any

async def fetch_latest_profiles() -> List[Dict[str, Any]]:
    """
    Fetches the latest token profiles from Dexscreener.
    Endpoint: https://api.dexscreener.com/token-profiles/latest/v1
    """
    url = "https://api.dexscreener.com/token-profiles/latest/v1"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)
            if response.status_code == 200:
                return response.json()
    except Exception as e:
        print(f"Error fetching token profiles: {e}")
    return []
