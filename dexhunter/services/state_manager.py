import json
from pathlib import Path
from typing import Any, Dict, Optional


STORE_PATH = Path(__file__).resolve().parents[1] / "database" / "user_state.json"

MAIN_MENU = "MAIN_MENU"
FILTER_MENU = "FILTER_MENU"
TRACKING_MENU = "TRACKING_MENU"
SETTING_VALUE_INPUT = "SETTING_VALUE_INPUT"


def set_navigation(user_id: int, state: str) -> None:
    _update_state(user_id, {"state": state, "mode": "navigation", "field": None})


def set_awaiting_input(user_id: int, field: str) -> None:
    _update_state(user_id, {"state": SETTING_VALUE_INPUT, "mode": "awaiting_input", "field": field})


def clear_input(user_id: int, next_state: str = FILTER_MENU) -> None:
    _update_state(user_id, {"state": next_state, "mode": "navigation", "field": None})


def get_state(user_id: int) -> Dict[str, Optional[str]]:
    store = _load_store()
    state = store.get(str(user_id), {})
    return {
        "state": state.get("state", MAIN_MENU),
        "mode": state.get("mode", "navigation"),
        "field": state.get("field"),
    }


def _update_state(user_id: int, state: Dict[str, Any]) -> None:
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    store = _load_store()
    store[str(user_id)] = state
    with STORE_PATH.open("w", encoding="utf-8") as handle:
        json.dump(store, handle, indent=2, sort_keys=True)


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
