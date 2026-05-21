from collections import deque
from typing import Deque, Final, Set

from telegram.ext import ContextTypes

from alert_engine import send_filtered_alert
from api_client import fetch_all_tokens
from normalizer import normalize_token
from user_filters import get_user_filters, list_users

MAX_PROCESSED_TOKENS: Final[int] = 5000
processed_tokens: Set[str] = set()
processed_order: Deque[str] = deque()


async def _scan_once(bot) -> None:
    try:
        raw_tokens = await fetch_all_tokens()
        for raw_token in raw_tokens:
            token = normalize_token(raw_token)
            if not token:
                continue

            token_key = f"{token.get('source')}:{token.get('chain')}:{token.get('contract')}:{token.get('symbol')}"
            if token_key in processed_tokens:
                continue
            processed_tokens.add(token_key)
            processed_order.append(token_key)
            while len(processed_order) > MAX_PROCESSED_TOKENS:
                oldest = processed_order.popleft()
                processed_tokens.discard(oldest)

            for user_id in list_users():
                filters = get_user_filters(user_id)
                if filters.get("paused"):
                    continue
                await send_filtered_alert(bot, user_id, token)
    except Exception as exc:
        print(f"Scanner error: {exc}")


async def scanner_job(context: ContextTypes.DEFAULT_TYPE) -> None:
    await _scan_once(context.bot)

