from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl

from fastapi import Header, HTTPException, status

from config import get_settings
from models import TelegramUser


@dataclass(frozen=True)
class TelegramAuthUser:
    telegram_user_id: int
    first_name: str = ""
    username: str = ""


def verify_telegram_init_data(init_data: str, bot_token: str, max_age_seconds: int = 86400) -> TelegramAuthUser:
    parsed = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = parsed.pop("hash", "")
    if not received_hash:
        raise ValueError("Missing Telegram initData hash")

    auth_date = int(parsed.get("auth_date", "0") or "0")
    if not auth_date or time.time() - auth_date > max_age_seconds:
        raise ValueError("Telegram initData is expired")

    data_check_string = "\n".join(f"{key}={value}" for key, value in sorted(parsed.items()))
    secret_key = hmac.new(
        key=b"WebAppData",
        msg=bot_token.encode(),
        digestmod=hashlib.sha256,
    ).digest()
    calculated_hash = hmac.new(
        key=secret_key,
        msg=data_check_string.encode(),
        digestmod=hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise ValueError("Invalid Telegram initData hash")

    user_payload = json.loads(parsed.get("user", "{}"))
    telegram_user_id = int(user_payload["id"])
    return TelegramAuthUser(
        telegram_user_id=telegram_user_id,
        first_name=user_payload.get("first_name", "") or "",
        username=user_payload.get("username", "") or "",
    )


async def require_telegram_user(
    x_telegram_init_data: str | None = Header(default=None, alias="X-Telegram-Init-Data"),
) -> TelegramAuthUser:
    settings = get_settings()
    if not x_telegram_init_data:
        if settings.dev_telegram_user_id:
            return TelegramAuthUser(telegram_user_id=settings.dev_telegram_user_id, first_name="Dev")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Telegram-Init-Data header",
        )

    try:
        return verify_telegram_init_data(x_telegram_init_data, settings.telegram_bot_token)
    except (KeyError, ValueError, json.JSONDecodeError) as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        ) from error


def to_storage_user(user: TelegramAuthUser) -> TelegramUser:
    return TelegramUser(
        telegram_user_id=user.telegram_user_id,
        first_name=user.first_name,
        username=user.username,
    )
