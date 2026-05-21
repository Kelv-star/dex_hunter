import asyncio
from telegram import BotCommand
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
)
from telegram.ext import filters as telegram_filters

from config import BOT_TOKEN
from handlers.commands import (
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
from handlers.router import handle_callback, handle_text_input
from services.scanner import scanner_job
from utils.lock import acquire_instance_lock, release_instance_lock


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(f"Update {update} caused error {context.error}")


def register_handlers(app: Application) -> None:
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


async def post_init(app: Application) -> None:
    await app.bot.set_my_commands(
        [
            BotCommand("start", "Initialize user profile"),
            BotCommand("help", "Show all commands"),
            BotCommand("setfilters", "Open filter setup flow"),
            BotCommand("viewfilters", "Show current filters"),
            BotCommand("resetfilters", "Clear all filters"),
            BotCommand("pause", "Stop alerts temporarily"),
            BotCommand("resume", "Resume alerts"),
            BotCommand("test", "Send sample filtered alert"),
        ]
    )

    if app.job_queue is None:
        raise RuntimeError(
            "Job queue is required. Install with: pip install 'python-telegram-bot[job-queue]'"
        )

    app.job_queue.run_repeating(scanner_job, interval=10, first=1)


def build_app() -> Application:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing from environment")

    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    register_handlers(app)
    app.add_error_handler(error_handler)
    return app


def main() -> None:
    acquire_instance_lock()
    try:
        app = build_app()
        app.run_polling(drop_pending_updates=False, poll_interval=3, bootstrap_retries=-1)
    finally:
        release_instance_lock()


if __name__ == "__main__":
    main()
