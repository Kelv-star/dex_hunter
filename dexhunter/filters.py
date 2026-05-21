from typing import Dict, Any

DEFAULT_FILTERS = {
    "min_liquidity": 0,
    "max_liquidity": None,
    "min_x_followers": 0,
    "min_telegram_members": 0,
    "min_discord_members": 0,
    "require_socials": False,
    "require_verified": False,
    "mode": "custom"
}

# In-memory storage for user specific filters. Keys are chat_id (int)
user_settings = {}

def get_user_filters(chat_id: int) -> Dict[str, Any]:
    if chat_id not in user_settings:
        user_settings[chat_id] = DEFAULT_FILTERS.copy()
    return user_settings[chat_id]

def update_user_filter(chat_id: int, key: str, value: Any):
    filters = get_user_filters(chat_id)
    if key in filters:
        filters[key] = value
        if key != "mode":
            filters["mode"] = "custom"

def set_mode(chat_id: int, mode: str):
    filters = get_user_filters(chat_id)
    if mode == "strict":
        filters["min_liquidity"] = 50000
        filters["require_socials"] = True
        filters["require_verified"] = True
        filters["mode"] = "strict"
    elif mode == "normal":
        filters["min_liquidity"] = 10000
        filters["require_socials"] = False
        filters["require_verified"] = False
        filters["mode"] = "normal"
    elif mode == "loose":
        filters["min_liquidity"] = 0
        filters["require_socials"] = False
        filters["require_verified"] = False
        filters["mode"] = "loose"

def passes_filters(token_data: Dict[str, Any], chat_id: int) -> bool:
    """
    Evaluates token data against user filters.
    Returns True if it passes ALL filters, False otherwise.
    STRICT RULE: Only return True if it completely matches.
    """
    f = get_user_filters(chat_id)
    
    liq = token_data.get("liquidity", 0)
    socials = token_data.get("socials", {})
    x_data = socials.get("x", {})
    tg_data = socials.get("tg", {})
    dc_data = socials.get("discord", {})
    
    # 1. Liquidity checks
    if f["min_liquidity"] and liq < f["min_liquidity"]:
        return False
    if f["max_liquidity"] and liq > f["max_liquidity"]:
        return False
        
    # 2. Require socials check
    has_any_social = bool(x_data.get("url") or tg_data.get("url") or dc_data.get("url"))
    if f["require_socials"] and not has_any_social:
        return False
        
    # 3. Social count checks
    def check_social_count(count_val, threshold):
        if threshold <= 0: return True
        if not count_val or count_val == "Unknown": return False # Fail safe if we require count but have none
        try:
            return int(count_val) >= threshold
        except ValueError:
            return False

    if not check_social_count(x_data.get("followers"), f["min_x_followers"]):
        return False
    if not check_social_count(tg_data.get("members"), f["min_telegram_members"]):
        return False
    if not check_social_count(dc_data.get("members"), f["min_discord_members"]):
        return False

    # 4. Require verified
    if f["require_verified"] and not token_data.get("verified", False):
        return False

    return True
