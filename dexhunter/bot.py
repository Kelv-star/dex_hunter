from telegram.ext import CallbackQueryHandler, CommandHandler, MessageHandler
from telegram.ext import filters as telegram_filters
from telegram.ext import ContextTypes

from bot_commands import (
    addfilter_command,
    help_command,
    pause_command,
    removefilter_command,
    resetfilters_command,
    resume_command,
    setfilters_command,
    start_command,
    test_command,
    viewfilters_command,
)
from services.router import handle_callback, handle_text_input


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(f"Update {update} caused error {context.error}")


def register_handlers(app) -> None:
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("setfilters", setfilters_command))
    app.add_handler(CommandHandler("viewfilters", viewfilters_command))
    app.add_handler(CommandHandler("filters", viewfilters_command))
    app.add_handler(CommandHandler("resetfilters", resetfilters_command))
    app.add_handler(CommandHandler("addfilter", addfilter_command))
    app.add_handler(CommandHandler("removefilter", removefilter_command))
    app.add_handler(CommandHandler("pause", pause_command))
    app.add_handler(CommandHandler("resume", resume_command))
    app.add_handler(CommandHandler("test", test_command))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(telegram_filters.TEXT & ~telegram_filters.COMMAND, handle_text_input))
