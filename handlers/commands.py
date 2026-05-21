from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from services import filter_engine, state_manager
from services.alert_engine import build_alert_keyboard, format_alert, sample_token
from utils.keyboards.filter_menu import filters_menu_keyboard, filters_menu_text
from utils.keyboards.main_menu import main_menu_keyboard, main_menu_text
from utils.keyboards.reply_menu import main_reply_keyboard
from services.user_filters import (
    add_filter,
    format_filters,
    get_user_filters,
    initialize_user,
    remove_filter,
    reset_filters,
    set_paused,
)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    initialize_user(user_id)
    state_manager.set_navigation(user_id, state_manager.MAIN_MENU)
    await update.message.reply_text("Dex Hunter is ready.", reply_markup=main_reply_keyboard())
    await update.message.reply_text(main_menu_text(), reply_markup=main_menu_keyboard())


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Commands:\n"
        "/start - Initialize user profile\n"
        "/help - Show all commands\n"
        "/setfilters - Open filter setup flow\n"
        "/viewfilters - Show current filters\n"
        "/resetfilters - Clear all filters\n"
        "/addfilter marketcap <value>\n"
        "/addfilter liquidity <value>\n"
        "/addfilter volume <value>\n"
        "/addfilter age <minutes>\n"
        "/addfilter telegram <min_members>\n"
        "/addfilter discord <min_members>\n"
        "/addfilter x <min_followers>\n"
        "/addfilter ageunit <auto|s|m|h>  — set age display unit\n"
        "/removefilter <filter_name>\n"
        "/pause - Stop alerts temporarily\n"
        "/resume - Resume alerts\n"
        "/test - Send sample filtered alert"
    )


async def setfilters_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    initialize_user(user_id)
    state_manager.set_navigation(user_id, state_manager.FILTER_MENU)
    filters = get_user_filters(user_id)
    await update.message.reply_text(filters_menu_text(filters), reply_markup=filters_menu_keyboard(filters))


async def viewfilters_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    initialize_user(user_id)
    await update.message.reply_text(format_filters(get_user_filters(user_id)))


async def resetfilters_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    reset_filters(update.effective_chat.id)
    await update.message.reply_text("All filters reset. Alerts are paused until /resume.")


async def addfilter_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /addfilter <filter_name> <value>")
        return

    name = context.args[0]
    value = " ".join(context.args[1:])
    try:
        key = add_filter(update.effective_chat.id, name, value)
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return

    await update.message.reply_text(f"Updated {key}.")


async def removefilter_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if len(context.args) != 1:
        await update.message.reply_text("Usage: /removefilter <filter_name>")
        return

    try:
        key = remove_filter(update.effective_chat.id, context.args[0])
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return

    await update.message.reply_text(f"Removed {key}.")


async def pause_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    set_paused(update.effective_chat.id, True)
    await update.message.reply_text("Alerts paused.")


async def resume_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    set_paused(update.effective_chat.id, False)
    await update.message.reply_text("Alerts resumed.")


async def test_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    token = sample_token()
    allowed, passed = filter_engine.evaluate(token, get_user_filters(user_id))
    if not allowed:
        await update.message.reply_text("Sample token rejected by your active filters.")
        return
    await update.message.reply_text(
        format_alert(token, passed),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=build_alert_keyboard(token),
    )
