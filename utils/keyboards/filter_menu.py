from typing import Any, Dict

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


NUMERIC_FILTERS = {
    "min_market_cap": {
        "label": "Market Cap",
        "prompt": "Send minimum market cap in USD.",
    },
    "min_liquidity": {
        "label": "Liquidity",
        "prompt": "Send minimum liquidity in USD.",
    },
    "min_volume": {
        "label": "Volume",
        "prompt": "Send minimum 24h volume in USD.",
    },
    "max_age_minutes": {
        "label": "Token Age",
        "prompt": "Send max token age in minutes.",
    },
    "min_x_followers": {
        "label": "X Followers",
        "prompt": "Send minimum X follower count.",
    },
    "min_holders": {
        "label": "Minimum Holders",
        "prompt": "Send minimum holder count.",
    },
    "min_telegram_members": {
        "label": "Telegram Members",
        "prompt": "Send minimum Telegram member count.",
    },
    "min_discord_members": {
        "label": "Discord Members",
        "prompt": "Send minimum Discord member count.",
    },
}

CHAIN_OPTIONS = ["solana", "ethereum", "base", "bsc"]


def filters_menu_text(filters: Dict[str, Any]) -> str:
    chains = filters.get("allowed_chains") or ["all"]
    return (
        "Filters\n\n"
        f"Currently Tracking: {', '.join(chains)}\n"
        f"Market Cap: {_display(filters.get('min_market_cap'))}\n"
        f"Minimum Liquidity: {_display(filters.get('min_liquidity'))}\n"
        f"Minimum Volume: {_display(filters.get('min_volume'))}\n"
        f"Max Age: {_display(filters.get('max_age_minutes'))}\n"
        f"Minimum Followers: {_display(filters.get('min_x_followers'))}\n"
        f"Minimum Holders: {_display(filters.get('min_holders'))}\n"
        f"Verified Only: {_toggle(filters.get('verified_only'))}\n"
        f"Fresh Launch Only: {_toggle(filters.get('fresh_launch_only'))}\n"
        f"Alerts: {'Paused' if filters.get('paused') else 'Active'}"
    )


def filters_menu_keyboard(filters: Dict[str, Any]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(_label("min_market_cap", filters), callback_data="filters:min_market_cap:set")],
            [InlineKeyboardButton(_label("min_liquidity", filters), callback_data="filters:min_liquidity:set")],
            [InlineKeyboardButton(_label("min_volume", filters), callback_data="filters:min_volume:set")],
            [InlineKeyboardButton(_label("max_age_minutes", filters), callback_data="filters:max_age_minutes:set")],
            [InlineKeyboardButton(_label("min_x_followers", filters), callback_data="filters:min_x_followers:set")],
            [InlineKeyboardButton(_label("min_holders", filters), callback_data="filters:min_holders:set")],
            [
                InlineKeyboardButton(
                    f"{_toggle(filters.get('verified_only'))} ✅ Verified Only",
                    callback_data="filters:verified_only:toggle",
                ),
                InlineKeyboardButton(
                    f"{_toggle(filters.get('fresh_launch_only'))} 🔥 Fresh Launch",
                    callback_data="filters:fresh_launch_only:toggle",
                ),
            ],
            [
                InlineKeyboardButton("⛓️ Chain Selection", callback_data="filters:allowed_chains:show"),
                InlineKeyboardButton("🌐 Social Filters", callback_data="filters:socials:show"),
            ],
            [
                InlineKeyboardButton("🗑️ Remove Filter", callback_data="filters:remove:show"),
                InlineKeyboardButton("♻️ Reset Filters", callback_data="filters:all:reset"),
            ],
            [
                InlineKeyboardButton("◀️ Back", callback_data="nav:main:show"),
            ],
        ]
    )


def social_filters_keyboard(filters: Dict[str, Any]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(_label("min_telegram_members", filters), callback_data="filters:min_telegram_members:set")],
            [InlineKeyboardButton(_label("min_discord_members", filters), callback_data="filters:min_discord_members:set")],
            [InlineKeyboardButton(_label("min_x_followers", filters), callback_data="filters:min_x_followers:set")],
            [InlineKeyboardButton("Back", callback_data="filters:menu:show")],
        ]
    )


def remove_filters_keyboard(filters: Dict[str, Any]) -> InlineKeyboardMarkup:
    rows = []
    for field in NUMERIC_FILTERS:
        if filters.get(field) is not None:
            rows.append([InlineKeyboardButton(f"Remove {NUMERIC_FILTERS[field]['label']}", callback_data=f"filters:{field}:remove")])
    if filters.get("allowed_chains"):
        rows.append([InlineKeyboardButton("Remove Chains", callback_data="filters:allowed_chains:remove")])
    rows.append([InlineKeyboardButton("Back", callback_data="filters:menu:show")])
    return InlineKeyboardMarkup(rows)


def chains_keyboard(filters: Dict[str, Any]) -> InlineKeyboardMarkup:
    selected = set(filters.get("allowed_chains") or [])
    rows = []
    for chain in CHAIN_OPTIONS:
        marker = "On" if chain in selected else "Off"
        rows.append([InlineKeyboardButton(f"{marker} - {chain.title()}", callback_data=f"filters:chain:{chain}")])
    rows.append([InlineKeyboardButton("🌍 Track All Chains", callback_data="filters:chain:all")])
    rows.append([InlineKeyboardButton("◀️ Back", callback_data="filters:menu:show")])
    return InlineKeyboardMarkup(rows)


def prompt_for_field(field: str) -> str:
    return NUMERIC_FILTERS[field]["prompt"]


def _label(field: str, filters: Dict[str, Any]) -> str:
    return f"{NUMERIC_FILTERS[field]['label']}: {_display(filters.get(field))}"


def _display(value: Any) -> str:
    if value is None or value == "":
        return "Off"
    if isinstance(value, float) and value.is_integer():
        return f"{int(value):,}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)


def _toggle(value: Any) -> str:
    return "On" if value else "Off"
