from datetime import datetime, timezone
from typing import Any, Dict, Optional


def normalize_token(raw_token: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    source = raw_token.get("source")
    if source == "dexscreener":
        return normalize_dexscreener(raw_token)
    return None


def normalize_dexscreener(raw_token: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    pair_data = raw_token.get("pair_data") or {}
    profile = raw_token.get("profile") or {}
    pairs = pair_data.get("pairs") or []
    pair = _best_pair(pairs)
    if not pair:
        return None

    profile_links = profile.get("links") or []
    socials = _extract_profile_socials(profile_links)
    token_address = raw_token.get("token_address") or pair.get("baseToken", {}).get("address")
    chain = str(pair.get("chainId") or "unknown").lower()
    txns = pair.get("txns") or {}
    txns_h24 = txns.get("h24") or {}
    txns_h1 = txns.get("h1") or {}

    return {
        "source": "dexscreener",
        "symbol": str(pair.get("baseToken", {}).get("symbol") or "UNKNOWN"),
        "name": str(pair.get("baseToken", {}).get("name") or profile.get("name") or pair.get("baseToken", {}).get("symbol") or "UNKNOWN"),
        "chain": chain,
        "contract": token_address,
        "price": _to_float(pair.get("priceUsd") or pair.get("priceNative") or 0),
        "price_change": _to_float(_resolve_price_change(pair.get("priceChange"))),
        "price_change_1h": _to_float((pair.get("priceChange") or {}).get("h1")),
        "market_cap": _to_float(pair.get("marketCap") or pair.get("fdv") or 0),
        "volume": _to_float((pair.get("volume") or {}).get("h24") or 0),
        "liquidity": _to_float((pair.get("liquidity") or {}).get("usd") or 0),
        "holders": _to_int_or_none(profile.get("holders")),
        "age_seconds": _age_seconds(pair.get("pairCreatedAt")),
        "age_minutes": _age_seconds(pair.get("pairCreatedAt")) // 60,
        "txns_count": _txns_total(txns_h24),
        "txns_buy_h1": _optional_int(txns_h1.get("buys")),
        "txns_sell_h1": _optional_int(txns_h1.get("sells")),
        # These fields are not available from Dexscreener free API
        "ath_price": None,
        "ath_drop": None,
        "top10_pct": None,
        "top10_holders": None,
        "dev_sold": None,
        # dex_paid is inferred from pair labels (e.g. 'tokenLocked', 'DOXXED', 'SAFE')
        "dex_paid": _infer_dex_paid(pair.get("labels")),
        "verified": bool(profile.get("verified") or pair.get("verified")),
        # Social member counts are not available from Dexscreener — links only
        "telegram_members": None,
        "discord_members": None,
        "x_followers": None,
        "chart_url": _build_chart_url(chain, pair.get("pairAddress") or token_address),
        "buy_url": _build_buy_url(chain, token_address),
        "x_url": socials.get("twitter_url"),
        "telegram_url": socials.get("telegram_url"),
        "discord_url": socials.get("discord_url"),
        "website_url": socials.get("website_url"),
    }


def _best_pair(pairs: Any) -> Optional[Dict[str, Any]]:
    if not isinstance(pairs, list) or not pairs:
        return None
    return max(pairs, key=lambda pair: _to_float((pair.get("liquidity") or {}).get("usd")))


def _extract_profile_socials(links: Any) -> Dict[str, Optional[Any]]:
    result = {
        "twitter": None,
        "twitter_url": None,
        "telegram": None,
        "telegram_url": None,
        "discord": None,
        "discord_url": None,
        "website_url": None,
    }
    if not isinstance(links, list):
        return result
    for entry in links:
        if not isinstance(entry, dict):
            continue
        url = entry.get("url")
        link_type = str(entry.get("type") or entry.get("label") or "").lower()
        if not url:
            continue
        if "twitter" in link_type or "x" in link_type:
            result["twitter_url"] = url
            result["twitter"] = result["twitter"] or url
        elif "telegram" in link_type or "tg" in link_type:
            result["telegram_url"] = url
            result["telegram"] = result["telegram"] or url
        elif "discord" in link_type:
            result["discord_url"] = url
            result["discord"] = result["discord"] or url
        elif "website" in link_type or "site" in link_type:
            result["website_url"] = url
    return result


def _resolve_price_change(price_change: Any) -> float:
    if isinstance(price_change, dict):
        return _to_float(price_change.get("h24")) or _to_float(price_change.get("h1"))
    return _to_float(price_change)


def _infer_dex_paid(labels: Any) -> Optional[bool]:
    """Infer whether the token has paid for Dexscreener promotion from pair labels."""
    if not isinstance(labels, list) or not labels:
        return None
    # All entries lowercased for consistent matching
    paid_indicators = {"tokenlocked", "doxxed", "safe", "trending", "featured"}
    label_set = {str(lbl).lower() for lbl in labels}
    return bool(label_set & paid_indicators)


_CHAIN_CHART_BASE: dict = {
    "solana": "https://dexscreener.com/solana/{pair}",
    "ethereum": "https://dexscreener.com/ethereum/{pair}",
    "bsc": "https://dexscreener.com/bsc/{pair}",
    "base": "https://dexscreener.com/base/{pair}",
    "arbitrum": "https://dexscreener.com/arbitrum/{pair}",
    "polygon": "https://dexscreener.com/polygon/{pair}",
    "avalanche": "https://dexscreener.com/avalanche/{pair}",
}

_CHAIN_BUY_BASE: dict = {
    "solana": "https://jup.ag/swap/SOL-{token}",
    "ethereum": "https://app.uniswap.org/swap?outputCurrency={token}&chain=mainnet",
    "bsc": "https://pancakeswap.finance/swap?outputCurrency={token}",
    "base": "https://app.uniswap.org/swap?outputCurrency={token}&chain=base",
    "arbitrum": "https://app.uniswap.org/swap?outputCurrency={token}&chain=arbitrum",
    "polygon": "https://app.uniswap.org/swap?outputCurrency={token}&chain=polygon",
    "avalanche": "https://traderjoexyz.com/avalanche/trade?outputCurrency={token}",
}


def _build_chart_url(chain: str, pair_address: Optional[str]) -> Optional[str]:
    if not pair_address:
        return None
    template = _CHAIN_CHART_BASE.get(chain)
    if not template:
        return f"https://dexscreener.com/search?q={pair_address}"
    return template.format(pair=pair_address)


def _build_buy_url(chain: str, token_address: Optional[str]) -> Optional[str]:
    if not token_address:
        return None
    template = _CHAIN_BUY_BASE.get(chain)
    if not template:
        return None
    return template.format(token=token_address)


def _txns_total(txns: Any) -> int:
    if not isinstance(txns, dict):
        return 0
    return _optional_int(txns.get("buys")) + _optional_int(txns.get("sells"))


def _age_seconds(pair_created_at: Any) -> int:
    created_ms = _to_int(pair_created_at)
    if created_ms <= 0:
        return 0
    created = datetime.fromtimestamp(created_ms / 1000, tz=timezone.utc)
    return max(0, int((datetime.now(timezone.utc) - created).total_seconds()))


def _truncate_contract(contract: Optional[str]) -> str:
    if not contract:
        return "Unknown"
    contract = str(contract)
    if len(contract) <= 12:
        return contract
    return f"{contract[:6]}...{contract[-6:]}"


def _to_float(value: Any) -> float:
    try:
        if value is None or value == "":
            return 0.0
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _to_int(value: Any) -> int:
    try:
        if value is None or value == "":
            return 0
        return int(float(value))
    except (TypeError, ValueError):
        return 0


def _optional_int(value: Any) -> int:
    """Convert to int, returning 0 for missing values (use for txn counts)."""
    if value is None or value == "":
        return 0
    return _to_int(value)


def _to_int_or_none(value: Any) -> Optional[int]:
    """Convert to int, returning None for missing values (use for optional metrics like holders)."""
    if value is None or value == "":
        return None
    return _to_int(value)
