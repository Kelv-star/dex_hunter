from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from services import filter_engine, state_manager
from services.alert_engine import build_alert_keyboard, format_alert, sample_token
from utils.keyboards.filter_menu import (
    chains_keyboard,
    filters_menu_keyboard,
    filters_menu_text,
    prompt_for_field,
    remove_filters_keyboard,
    social_filters_keyboard,
)
from utils.keyboards.main_menu import main_menu_keyboard, main_menu_text
from utils.keyboards.reply_menu import (
    HELP,
    PAUSE,
    RESET_FILTERS,
    RESUME,
    SET_FILTERS,
    START,
    TEST,
    VIEW_FILTERS,
    main_reply_keyboard,
)
from services.user_filters import (
    add_filter,
    format_filters,
    get_user_filters,
    initialize_user,
    remove_filter,
    reset_filters,
    set_paused,
    toggle_boolean_filter,
    toggle_chain,
)


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    initialize_user(user_id)
    state_manager.set_navigation(user_id, state_manager.MAIN_MENU)
    await _send_or_edit(update, main_menu_text(), main_menu_keyboard())


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    user_id = query.message.chat.id
    initialize_user(user_id)

    module, field, action = _parse_callback(query.data)

    if module == "nav" and field == "main":
        await _render_main(query, user_id)
        return

    if module == "filters":
        await _route_filters(query, user_id, field, action)
        return

    if module == "tracking":
        state_manager.set_navigation(user_id, state_manager.TRACKING_MENU)
        await query.edit_message_text(
            "Token tracking\n\nUse alerts to control scanning.",
            reply_markup=_tracking_keyboard(get_user_filters(user_id)),
        )
        return

    if module == "alerts":
        await _route_alerts(query, user_id, action)
        return

    if module == "help":
        await query.edit_message_text(_help_text(), reply_markup=main_menu_keyboard())
        return

    await query.edit_message_text(
        "This section is reserved for the next module.",
        reply_markup=main_menu_keyboard(),
    )


async def handle_text_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    user_state = state_manager.get_state(user_id)
    if user_state.get("mode") != "awaiting_input":
        await _route_reply_button(update, context, user_id)
        return

    field = user_state.get("field")
    if not field:
        state_manager.clear_input(user_id)
        await update.message.reply_text("Input state expired.", reply_markup=filters_menu_keyboard(get_user_filters(user_id)))
        return

    value = update.message.text.strip()
    try:
        add_filter(user_id, field, value)
    except ValueError as exc:
        await update.message.reply_text(str(exc))
        return

    state_manager.clear_input(user_id)
    filters = get_user_filters(user_id)
    await update.message.reply_text(filters_menu_text(filters), reply_markup=filters_menu_keyboard(filters))


async def run_test_alert(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_chat.id
    token = sample_token()
    allowed, passed = filter_engine.evaluate(token, get_user_filters(user_id))
    if not allowed:
        await update.effective_message.reply_text("Sample token rejected by your active filters.")
        return
    await update.effective_message.reply_text(
        format_alert(token, passed),
        parse_mode=ParseMode.HTML,
        disable_web_page_preview=True,
        reply_markup=build_alert_keyboard(token),
    )


async def _route_filters(query, user_id: int, field: str, action: str) -> None:
    if field == "menu":
        await _render_filters(query, user_id)
        return

    if field == "view":
        await query.edit_message_text(format_filters(get_user_filters(user_id)), reply_markup=main_menu_keyboard())
        return

    if field == "all" and action == "reset":
        reset_filters(user_id)
        await _render_filters(query, user_id)
        return

    if field == "remove":
        filters = get_user_filters(user_id)
        await query.edit_message_text(
            "Select a filter to clear.",
            reply_markup=remove_filters_keyboard(filters),
        )
        return

    if action == "remove":
        remove_filter(user_id, field)
        await _render_filters(query, user_id)
        return

    if field == "socials":
        state_manager.set_navigation(user_id, state_manager.FILTER_MENU)
        filters = get_user_filters(user_id)
        await query.edit_message_text("Social filters", reply_markup=social_filters_keyboard(filters))
        return

    if field == "allowed_chains":
        state_manager.set_navigation(user_id, state_manager.FILTER_MENU)
        filters = get_user_filters(user_id)
        await query.edit_message_text("Chain selection", reply_markup=chains_keyboard(filters))
        return

    if field == "chain":
        toggle_chain(user_id, action)
        filters = get_user_filters(user_id)
        await query.edit_message_text("Chain selection", reply_markup=chains_keyboard(filters))
        return

    if action == "toggle":
        toggle_boolean_filter(user_id, field)
        await _render_filters(query, user_id)
        return

    if action == "set":
        state_manager.set_awaiting_input(user_id, field)
        await query.edit_message_text(prompt_for_field(field))
        return

    await _render_filters(query, user_id)


async def _route_reply_button(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int) -> None:
    text = (update.message.text or "").strip()
    if text not in {START, HELP, SET_FILTERS, VIEW_FILTERS, RESET_FILTERS, PAUSE, RESUME, TEST}:
        await update.message.reply_text("Use the menu buttons to configure Dex Hunter.", reply_markup=main_reply_keyboard())
        return

    await _delete_user_message(update)

    if text == START:
        initialize_user(user_id)
        state_manager.set_navigation(user_id, state_manager.MAIN_MENU)
        await context.bot.send_message(chat_id=user_id, text="Dex Hunter is ready.", reply_markup=main_reply_keyboard())
        await context.bot.send_message(chat_id=user_id, text=main_menu_text(), reply_markup=main_menu_keyboard())
        return

    if text == HELP:
        await context.bot.send_message(chat_id=user_id, text=_help_text(), reply_markup=main_reply_keyboard())
        return

    if text == SET_FILTERS:
        initialize_user(user_id)
        state_manager.set_navigation(user_id, state_manager.FILTER_MENU)
        filters = get_user_filters(user_id)
        await context.bot.send_message(chat_id=user_id, text=filters_menu_text(filters), reply_markup=filters_menu_keyboard(filters))
        return

    if text == VIEW_FILTERS:
        initialize_user(user_id)
        await context.bot.send_message(chat_id=user_id, text=format_filters(get_user_filters(user_id)), reply_markup=main_reply_keyboard())
        return

    if text == RESET_FILTERS:
        reset_filters(user_id)
        await context.bot.send_message(chat_id=user_id, text="All filters reset. Alerts are paused until Resume.", reply_markup=main_reply_keyboard())
        return

    if text == PAUSE:
        set_paused(user_id, True)
        await context.bot.send_message(chat_id=user_id, text="Alerts paused.", reply_markup=main_reply_keyboard())
        return

    if text == RESUME:
        set_paused(user_id, False)
        await context.bot.send_message(chat_id=user_id, text="Alerts resumed.", reply_markup=main_reply_keyboard())
        return

    if text == TEST:
        token = sample_token()
        allowed, passed = filter_engine.evaluate(token, get_user_filters(user_id))
        if not allowed:
            await context.bot.send_message(
                chat_id=user_id,
                text="Sample token rejected by your active filters.",
                reply_markup=main_reply_keyboard(),
            )
            return
        await context.bot.send_message(
            chat_id=user_id,
            text=format_alert(token, passed),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
            reply_markup=build_alert_keyboard(token),
        )


async def _route_alerts(query, user_id: int, action: str) -> None:
    if action == "run":
        token = sample_token()
        allowed, passed = filter_engine.evaluate(token, get_user_filters(user_id))
        if not allowed:
            await query.edit_message_text("Sample token rejected by your active filters.", reply_markup=main_menu_keyboard())
            return
        await query.edit_message_text(
            format_alert(token, passed),
            parse_mode=ParseMode.HTML,
            disable_web_page_preview=True,
            reply_markup=build_alert_keyboard(token),
        )
        return

    if action == "pause":
        set_paused(user_id, True)
    elif action == "resume":
        set_paused(user_id, False)
    filters = get_user_filters(user_id)
    await query.edit_message_text(
        f"Alerts are {'paused' if filters.get('paused') else 'active'}.",
        reply_markup=_tracking_keyboard(filters),
    )


async def _render_main(query, user_id: int) -> None:
    state_manager.set_navigation(user_id, state_manager.MAIN_MENU)
    await query.edit_message_text(main_menu_text(), reply_markup=main_menu_keyboard())


async def _render_filters(query, user_id: int) -> None:
    state_manager.set_navigation(user_id, state_manager.FILTER_MENU)
    filters = get_user_filters(user_id)
    await query.edit_message_text(filters_menu_text(filters), reply_markup=filters_menu_keyboard(filters))


async def _send_or_edit(update: Update, text: str, reply_markup) -> None:
    if update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=reply_markup)
    else:
        await update.effective_message.reply_text(text, reply_markup=reply_markup)


async def _delete_user_message(update: Update) -> None:
    try:
        await update.message.delete()
    except Exception as exc:
        print(f"Could not delete reply button message: {exc}")


def _parse_callback(data: str) -> tuple[str, str, str]:
    parts = data.split(":", 2)
    while len(parts) < 3:
        parts.append("")
    return parts[0], parts[1], parts[2]


def _tracking_keyboard(filters):
    from telegram import InlineKeyboardButton, InlineKeyboardMarkup

    if filters.get("paused"):
        toggle = InlineKeyboardButton("Resume", callback_data="alerts:status:resume")
    else:
        toggle = InlineKeyboardButton("Pause", callback_data="alerts:status:pause")
    return InlineKeyboardMarkup([[toggle], [InlineKeyboardButton("Back", callback_data="nav:main:show")]])


def _help_text() -> str:
    return (
        "Commands:\n"
        "/start - Initialize user profile\n"
        "/help - Show all commands\n"
        "/setfilters - Open filter setup flow\n"
        "/viewfilters - Show current filters\n"
        "/resetfilters - Clear all filters\n"
        "/addfilter marketcap <value>\n"
        "/addfilter liquidity <value>\n"
        "/addfilter volume <value>\n"
        "/addfilter age <value>\n"
        "/addfilter telegram <min_members>\n"
        "/addfilter discord <min_members>\n"
        "/addfilter x <min_followers>\n"
        "/removefilter <filter_name>\n"
        "/pause - Stop alerts temporarily\n"
        "/resume - Resume alerts\n"
        "/test - Send sample filtered alert"
    )
