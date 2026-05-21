from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def main_menu_text() -> str:
    return "Dex Hunter\n\nTap a button."


def main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("🚀 Start", callback_data="nav:main:show"),
                InlineKeyboardButton("❓ Help", callback_data="help:menu:show"),
            ],
            [
                InlineKeyboardButton("⚙️ Set Filters", callback_data="filters:menu:show"),
                InlineKeyboardButton("👀 View Filters", callback_data="filters:view:show"),
            ],
            [
                InlineKeyboardButton("♻️ Reset Filters", callback_data="filters:all:reset"),
                InlineKeyboardButton("🧪 Test Alert", callback_data="alerts:test:run"),
            ],
            [
                InlineKeyboardButton("⏸️ Pause", callback_data="alerts:status:pause"),
                InlineKeyboardButton("▶️ Resume", callback_data="alerts:status:resume"),
            ],
        ]
    )
