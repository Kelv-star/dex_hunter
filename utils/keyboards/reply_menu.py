from telegram import KeyboardButton, ReplyKeyboardMarkup


START = "🚀 Start"
HELP = "❓ Help"
SET_FILTERS = "⚙️ Set Filters"
VIEW_FILTERS = "👀 View Filters"
RESET_FILTERS = "♻️ Reset Filters"
PAUSE = "⏸️ Pause"
RESUME = "▶️ Resume"
TEST = "🧪 Test Alert"


def main_reply_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton(START), KeyboardButton(HELP)],
            [KeyboardButton(SET_FILTERS), KeyboardButton(VIEW_FILTERS)],
            [KeyboardButton(RESET_FILTERS), KeyboardButton(TEST)],
            [KeyboardButton(PAUSE), KeyboardButton(RESUME)],
        ],
        resize_keyboard=True,
        is_persistent=True,
    )
