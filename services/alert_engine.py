from html import escape
from typing import Any, Dict, Optional

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode

from services import filter_engine
from services.user_filters import get_user_filters


def _format_currency(value: Any, precision: int = 2) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "Unknown"
    if number >= 1_000_000_000:
        return f"${number / 1_000_000_000:.2f}B"
    if number >= 1_000_000:
        return f"${number / 1_000_000:.2f}M"
    if number >= 1_000:
        return f"${number / 1_000:.2f}K"
    return f"${number:.{precision}f}"


def _format_percent(value: Any) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "0.0%"
    sign = "+" if number >= 0 else ""
    return f"{sign}{number:.1f}%"


def _format_age(age_seconds: Any, unit: str = "auto") -> str:
    """Format token age from seconds.

    unit: 'auto' — smart conversion (s→m→h→d, capped at days)
          's'    — always show seconds
          'm'    — always show minutes
          'h'    — always show hours
    """
    try:
        secs = int(float(age_seconds))
    except (TypeError, ValueError):
        return "Unknown"
    if secs <= 0:
        return "< 1s"

    unit = str(unit).lower() if unit else "auto"

    if unit == "s":
        return f"{secs}s"
    if unit == "m":
        return f"{secs // 60}m"
    if unit == "h":
        hrs = secs / 3600
        return f"{hrs:.1f}h"

    # auto: cascade s → m → h → d
    if secs < 60:
        return f"{secs}s"
    mins = secs // 60
    if mins < 60:
        return f"{mins}m"
    hours = mins // 60
    if hours < 24:
        return f"{hours}h"
    days = hours // 24
    return f"{days}d"


def _truncate_contract(contract: Optional[str]) -> str:
    if not contract:
        return "Unknown"
    contract = str(contract)
    if len(contract) <= 12:
        return contract
    return f"{contract[:6]}...{contract[-6:]}"


def _unknown(value: Any) -> str:
    return "Unknown" if value is None else str(value)


def _card_label(key: str) -> str:
    labels = {
        "min_market_cap": "Market Cap",
        "max_market_cap": "Market Cap",
        "min_liquidity": "Liquidity",
        "min_volume": "Volume",
        "min_holders": "Holders",
        "min_telegram_members": "Telegram",
        "min_discord_members": "Discord",
        "min_x_followers": "X",
        "verified_only": "Verified",
        "fresh_launch_only": "Fresh Launch",
    }
    return labels.get(key, key.replace("_", " ").title())


async def send_filtered_alert(bot: Any, chat_id: int, token: Dict[str, Any]) -> bool:
    user_filters = get_user_filters(chat_id)
    allowed, passed_filters = filter_engine.evaluate(token, user_filters)
    if not allowed:
        return False

    age_unit = user_filters.get("age_unit", "auto") or "auto"

    await bot.send_message(
        chat_id=chat_id,
        text=format_alert(token, passed_filters, age_unit=age_unit),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=build_alert_keyboard(token),
    )
    return True


def format_alert(token: Dict[str, Any], passed_filters: list[str], age_unit: str = "auto") -> str:
    symbol = escape(str(token.get("symbol", "UNKNOWN")))
    name = escape(str(token.get("name", symbol)))
    contract = token.get("contract") or "Unknown"
    chain = escape(str(token.get("chain", "unknown")).upper())
    age = _format_age(token.get("age_seconds") or (token.get("age_minutes", 0) * 60), unit=age_unit)

    price = _format_currency(token.get("price"), precision=6)
    price_change_24h = _format_percent(token.get("price_change"))
    price_change_1h = _format_percent(token.get("price_change_1h"))
    market_cap = _format_currency(token.get("market_cap"))
    volume = _format_currency(token.get("volume"))
    liquidity = _format_currency(token.get("liquidity"))

    # Transaction counts (1h buys / sells)
    buys_1h = token.get("txns_buy_h1") or 0
    sells_1h = token.get("txns_sell_h1") or 0
    txns_text = f"{buys_1h}B / {sells_1h}S"

    dex_paid = token.get("dex_paid")
    if dex_paid is True:
        dex_paid_text = "Yes ✅"
    elif dex_paid is False:
        dex_paid_text = "No ❌"
    else:
        dex_paid_text = "Unknown"

    verified = "Yes ✅" if token.get("verified") else "No ❌"
    source = "DexScreener" if str(token.get("source", "")).lower() == "dexscreener" else escape(str(token.get("source", "Unknown")))

    # Build clickable HTML hyperlinks for each available social/link
    def _link(label: str, url: Optional[str]) -> Optional[str]:
        if not url:
            return None
        return f'<a href="{escape(url)}">{label}</a>'

    social_links = [
        _link("𝕏", token.get("x_url")),
        _link("Telegram", token.get("telegram_url")),
        _link("Discord", token.get("discord_url")),
        _link("Website", token.get("website_url")),
    ]
    socials_text = " · ".join(lnk for lnk in social_links if lnk) or "None"

    passed = [f"{_card_label(item)}" for item in passed_filters]
    passed_text = ", ".join(passed) if passed else "None"

    # Truncate contract for display
    contract_display = _truncate_contract(contract)

    lines = [
        "🚨 <b>NEW TOKEN MATCHED FILTERS</b> 🚨",
        "",
        f"🪙 <b>{symbol}</b>" + (f" ({name})" if name != symbol else ""),
        f"🔗 <b>CA:</b> <code>{escape(contract_display)}</code>",
        f"🌐 <b>Chain:</b> {chain}   ⏱ <b>Age:</b> {age}   🔎 {source}",
        "",
        "━━━━━━━━━━━━━━━",
        "",
        f"📈 <b>Price:</b> {price}  <b>1h:</b> {price_change_1h}  <b>24h:</b> {price_change_24h}",
        f"💰 <b>MC:</b> {market_cap}   📊 <b>VOL:</b> {volume}   💧 <b>LIQ:</b> {liquidity}",
        "",
        "━━━━━━━━━━━━━━━",
        "",
        f"🔄 <b>Txns (1h):</b> {txns_text}",
        f"🛡 <b>Verified:</b> {verified}   💎 <b>Dex Paid:</b> {dex_paid_text}",
        f"📣 <b>Socials:</b> {socials_text}",
        "",
        "━━━━━━━━━━━━━━━",
        "",
        f"✅ <b>Filters Passed:</b> {escape(passed_text)}",
    ]

    return "\n".join(lines)


def build_alert_keyboard(token: Dict[str, Any]) -> Optional[InlineKeyboardMarkup]:
    rows = []
    chart_url = token.get("chart_url")
    buy_url = token.get("buy_url")
    x_url = token.get("x_url")
    telegram_url = token.get("telegram_url")
    discord_url = token.get("discord_url")
    website_url = token.get("website_url")

    if chart_url or buy_url:
        row = []
        if chart_url:
            row.append(InlineKeyboardButton(text="📊 Chart", url=chart_url))
        if buy_url:
            row.append(InlineKeyboardButton(text="💰 Buy", url=buy_url))
        if row:
            rows.append(row)

    social_row = []
    if x_url:
        social_row.append(InlineKeyboardButton(text="🐦 X", url=x_url))
    if telegram_url:
        social_row.append(InlineKeyboardButton(text="💬 Telegram", url=telegram_url))
    if discord_url:
        social_row.append(InlineKeyboardButton(text="🎮 Discord", url=discord_url))
    if website_url:
        social_row.append(InlineKeyboardButton(text="🌐 Website", url=website_url))
    if social_row:
        rows.append(social_row)

    return InlineKeyboardMarkup(rows) if rows else None


def sample_token() -> Dict[str, Any]:
    return {
        "symbol": "LOBSTER",
        "name": "Lobstercoin",
        "chain": "solana",
        "price": 0.0001643,
        "price_change": 12.5,
        "price_change_1h": 8.2,
        "market_cap": 142000.0,
        "volume": 264000.0,
        "liquidity": 57000.0,
        "holders": None,
        "age_seconds": 87 * 60,   # 87 minutes
        "age_minutes": 87,
        "txns_buy_h1": 312,
        "txns_sell_h1": 98,
        "telegram_members": None,
        "discord_members": None,
        "x_followers": None,
        "source": "dexscreener",
        "contract": "Cnqz4KL7PkHZQhbdFWwkpump",
        "verified": False,
        "dex_paid": True,
        "chart_url": "https://dexscreener.com/solana/Cnqz4KL7PkHZQhbdFWwkpump",
        "buy_url": "https://jup.ag/swap/SOL-Cnqz4KL7PkHZQhbdFWwkpump",
        "x_url": "https://x.com/LOBSTER",
        "telegram_url": "https://t.me/lobstercoin",
        "discord_url": None,
        "website_url": "https://lobstercoin.io",
    }
