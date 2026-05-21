from typing import Any, Dict, List, Tuple


def evaluate(token: Dict[str, Any], user_filters: Dict[str, Any]) -> Tuple[bool, List[str]]:
    passed: List[str] = []

    checks = [
        ("min_market_cap", _gte(token.get("market_cap"), user_filters.get("min_market_cap"))),
        ("max_market_cap", _lte(token.get("market_cap"), user_filters.get("max_market_cap"))),
        ("min_liquidity", _gte(token.get("liquidity"), user_filters.get("min_liquidity"))),
        ("min_volume", _gte(token.get("volume"), user_filters.get("min_volume"))),
        ("min_holders", _gte(token.get("holders"), user_filters.get("min_holders"))),
        ("max_age_minutes", _lte(token.get("age_minutes"), user_filters.get("max_age_minutes"))),
        ("fresh_launch_only", _fresh_launch(token.get("age_minutes"), user_filters)),
        ("verified_only", _verified(token.get("verified"), user_filters.get("verified_only"))),
        (
            "min_telegram_members",
            _social_gte(token.get("telegram_members"), user_filters.get("min_telegram_members")),
        ),
        (
            "min_discord_members",
            _social_gte(token.get("discord_members"), user_filters.get("min_discord_members")),
        ),
        ("min_x_followers", _social_gte(token.get("x_followers"), user_filters.get("min_x_followers"))),
        ("allowed_sources", _allowed_source(token.get("source"), user_filters.get("allowed_sources"))),
        ("allowed_chains", _allowed_chain(token.get("chain"), user_filters.get("allowed_chains"))),
    ]

    for name, result in checks:
        if result is None:
            continue
        if not result:
            return False, passed
        passed.append(name)

    return True, passed


def _is_active(value: Any) -> bool:
    return value is not None and value != "" and value != []


def _gte(actual: Any, expected: Any) -> bool | None:
    if not _is_active(expected):
        return None
    if actual is None:
        return None
    return _number(actual) >= _number(expected)


def _lte(actual: Any, expected: Any) -> bool | None:
    if not _is_active(expected):
        return None
    return _number(actual) <= _number(expected)


def _social_gte(actual: Any, expected: Any) -> bool | None:
    if not _is_active(expected):
        return None
    if actual is None:
        return None
    return _number(actual) >= _number(expected)


def _allowed_source(source: Any, allowed_sources: Any) -> bool | None:
    if not _is_active(allowed_sources):
        return None
    return str(source).lower() in {str(item).lower() for item in allowed_sources}


def _allowed_chain(chain: Any, allowed_chains: Any) -> bool | None:
    if not _is_active(allowed_chains):
        return None
    return str(chain).lower() in {str(item).lower() for item in allowed_chains}


def _verified(actual: Any, expected: Any) -> bool | None:
    if not expected:
        return None
    return bool(actual)


def _fresh_launch(age_minutes: Any, user_filters: Dict[str, Any]) -> bool | None:
    if not user_filters.get("fresh_launch_only"):
        return None
    max_age = user_filters.get("max_age_minutes") or 60
    return _number(age_minutes) <= _number(max_age)


def _number(value: Any) -> float:
    try:
        if value is None or value == "":
            return 0.0
        return float(value)
    except (TypeError, ValueError):
        return 0.0
