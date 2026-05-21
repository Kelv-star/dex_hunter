import httpx
from typing import List, Dict, Any, Optional

async def fetch_pair_data(token_address: str) -> Optional[Dict[str, Any]]:
    """
    Fetches pair data (liquidity, volume, etc) for a specific token.
    Endpoint: https://api.dexscreener.com/latest/dex/tokens/{token_address}
    """
    url = f"https://api.dexscreener.com/latest/dex/tokens/{token_address}"
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=10.0)
            if response.status_code == 200:
                data = response.json()
                pairs = data.get("pairs", [])
                if not pairs:
                    return None
                
                # Pick the pair with the highest liquidity
                pairs_sorted = sorted(
                    pairs, 
                    key=lambda x: x.get("liquidity", {}).get("usd", 0), 
                    reverse=True
                )
                best_pair = pairs_sorted[0]
                return {
                    "liquidity": best_pair.get("liquidity", {}).get("usd", 0),
                    "volume_24h": best_pair.get("volume", {}).get("h24", 0),
                    "price_change_24h": best_pair.get("priceChange", {}).get("h24", 0),
                    "chain": best_pair.get("chainId", "unknown"),
                    "contract": token_address,
                    "symbol": best_pair.get("baseToken", {}).get("symbol", "UNKNOWN")
                }
    except Exception as e:
        print(f"Error fetching pair data for {token_address}: {e}")
    return None
