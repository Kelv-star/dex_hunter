import asyncio
from telegram import BotCommand
from telegram.ext import Application

from bot import register_handlers, error_handler
from config import BOT_TOKEN
from services.scanner import scanner_job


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
