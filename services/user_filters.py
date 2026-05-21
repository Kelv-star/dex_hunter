import json
from pathlib import Path
from typing import Any, Dict, List


STORE_PATH = Path(__file__).resolve().parents[1] / "database" / "user_filters.json"

DEFAULT_FILTERS: Dict[str, Any] = {
    "min_market_cap": None,
    "max_market_cap": None,
    "min_liquidity": None,
    "min_volume": None,
    "min_holders": None,
    "max_age_minutes": None,
    "min_telegram_members": None,
    "min_discord_members": None,
    "min_x_followers": None,
    "allowed_sources": ["dexscreener"],
    "allowed_chains": [],
    "verified_only": False,
    "fresh_launch_only": False,
    "age_unit": "auto",   # auto | s | m | h
    "paused": False,
}

FILTER_ALIASES = {
    "marketcap": "min_market_cap",
    "market_cap": "min_market_cap",
    "liquidity": "min_liquidity",
    "volume": "min_volume",
    "holders": "min_holders",
    "holder": "min_holders",
    "age": "max_age_minutes",
    "fresh": "fresh_launch_only",
    "verified": "verified_only",
    "telegram": "min_telegram_members",
    "discord": "min_discord_members",
    "x": "min_x_followers",
    "twitter": "min_x_followers",
    "source": "allowed_sources",
    "sources": "allowed_sources",
    "chain": "allowed_chains",
    "chains": "allowed_chains",
    "ageunit": "age_unit",
    "age_unit": "age_unit",
    "timeunit": "age_unit",
    "unit": "age_unit",
}


def initialize_user(user_id: int) -> Dict[str, Any]:
    store = _load_store()
    key = str(user_id)
    if key not in store:
        store[key] = DEFAULT_FILTERS.copy()
        _save_store(store)
    return store[key]


def get_user_filters(user_id: int) -> Dict[str, Any]:
    store = _load_store()
    filters = DEFAULT_FILTERS.copy()
    filters.update(store.get(str(user_id), {}))
    return _sanitize_filters(filters)


def list_users() -> List[int]:
    store = _load_store()
    return [int(user_id) for user_id in store.keys() if user_id.lstrip("-").isdigit()]


def add_filter(user_id: int, name: str, value: str) -> str:
    key = normalize_filter_name(name)
    if key not in DEFAULT_FILTERS or key == "paused":
        raise ValueError(f"Unsupported filter: {name}")

    parsed_value: Any
    if key == "allowed_sources":
        parsed_value = [item.strip().lower() for item in value.split(",") if item.strip()]
        invalid = [item for item in parsed_value if item != "dexscreener"]
        if invalid:
            raise ValueError("allowed_sources can only include dexscreener")
    elif key == "allowed_chains":
        parsed_value = [item.strip().lower() for item in value.split(",") if item.strip()]
    elif key in ("verified_only", "fresh_launch_only"):
        parsed_value = _parse_bool(value)
    elif key == "age_unit":
        parsed_value = value.strip().lower()
        if parsed_value not in ("auto", "s", "m", "h"):
            raise ValueError("age_unit must be one of: auto, s, m, h")
    else:
        parsed_value = _parse_number(value)

    _update(user_id, key, parsed_value)
    return key


def remove_filter(user_id: int, name: str) -> str:
    key = normalize_filter_name(name)
    if key not in DEFAULT_FILTERS or key == "paused":
        raise ValueError(f"Unsupported filter: {name}")
    _update(user_id, key, DEFAULT_FILTERS[key])
    return key


def reset_filters(user_id: int) -> None:
    store = _load_store()
    store[str(user_id)] = DEFAULT_FILTERS.copy()
    _save_store(store)


def set_paused(user_id: int, paused: bool) -> None:
    _update(user_id, "paused", paused)


def toggle_boolean_filter(user_id: int, name: str) -> bool:
    key = normalize_filter_name(name)
    if key not in ("verified_only", "fresh_launch_only"):
        raise ValueError(f"Unsupported toggle: {name}")
    filters = get_user_filters(user_id)
    next_value = not bool(filters.get(key))
    _update(user_id, key, next_value)
    return next_value


def toggle_chain(user_id: int, chain: str) -> None:
    chain = chain.strip().lower()
    if chain == "all":
        _update(user_id, "allowed_chains", [])
        return

    filters = get_user_filters(user_id)
    chains = set(filters.get("allowed_chains") or [])
    if chain in chains:
        chains.remove(chain)
    else:
        chains.add(chain)
    _update(user_id, "allowed_chains", sorted(chains))


def normalize_filter_name(name: str) -> str:
    clean = name.strip().lower()
    return FILTER_ALIASES.get(clean, clean)


def format_filters(filters: Dict[str, Any]) -> str:
    lines = ["Current filters:"]
    for key in DEFAULT_FILTERS:
        if key == "paused":
            continue
        value = filters.get(key)
        lines.append(f"{key}: {value if value is not None else 'off'}")
    lines.append(f"alerts: {'paused' if filters.get('paused') else 'active'}")
    return "\n".join(lines)


def _update(user_id: int, key: str, value: Any) -> None:
    store = _load_store()
    user_key = str(user_id)
    filters = DEFAULT_FILTERS.copy()
    filters.update(store.get(user_key, {}))
    filters[key] = value
    store[user_key] = filters
    _save_store(store)


def _parse_number(value: str) -> float:
    try:
        parsed = float(value.replace(",", ""))
    except ValueError as exc:
        raise ValueError(f"Invalid numeric value: {value}") from exc
    if parsed < 0:
        raise ValueError("Filter values cannot be negative")
    return parsed


def _parse_bool(value: str) -> bool:
    clean = value.strip().lower()
    if clean in ("true", "yes", "1", "on"):
        return True
    if clean in ("false", "no", "0", "off"):
        return False
    raise ValueError(f"Invalid boolean value: {value}")


def _sanitize_filters(filters: Dict[str, Any]) -> Dict[str, Any]:
    sources = filters.get("allowed_sources")
    if isinstance(sources, list):
        cleaned = [str(item).strip().lower() for item in sources if str(item).strip().lower() == "dexscreener"]
        filters["allowed_sources"] = cleaned or ["dexscreener"]
    return filters


def _load_store() -> Dict[str, Dict[str, Any]]:
    if not STORE_PATH.exists():
        return {}
    try:
        with STORE_PATH.open("r", encoding="utf-8") as handle:
            payload = json.load(handle)
        if isinstance(payload, dict):
            return payload
    except (OSError, json.JSONDecodeError):
        pass
    return {}


def _save_store(store: Dict[str, Dict[str, Any]]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with STORE_PATH.open("w", encoding="utf-8") as handle:
        json.dump(store, handle, indent=2, sort_keys=True)
