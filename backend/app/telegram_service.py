import re
from datetime import datetime, timezone

from telethon import TelegramClient
from telethon.errors import ChannelInvalidError, ChannelPrivateError, UsernameInvalidError
from telethon.sessions import StringSession

from app.config import settings
from app.models import RawPost


def _normalize_channel(raw: str) -> str:
    s = raw.strip()
    if not s:
        return s
    m = re.search(r"t\.me/([^/?#]+)", s, re.I)
    if m:
        s = m.group(1)
    if s.startswith("https://") or s.startswith("http://"):
        s = s.split("/")[-1]
    return s.lstrip("@")


async def fetch_recent_posts(
    channels: list[str],
    limit_per_channel: int,
) -> tuple[list[RawPost], str | None]:
    if not settings.telegram_api_id or not settings.telegram_api_hash:
        return [], "Set TELEGRAM_API_ID and TELEGRAM_API_HASH in .env"
    if not settings.telegram_session_string:
        return [], "Set TELEGRAM_SESSION_STRING (run scripts/gen_telegram_session.py)"

    session = StringSession(settings.telegram_session_string)
    client = TelegramClient(session, settings.telegram_api_id, settings.telegram_api_hash)
    out: list[RawPost] = []
    err_parts: list[str] = []

    await client.connect()
    if not await client.is_user_authorized():
        await client.disconnect()
        return [], "Telegram session invalid or expired. Regenerate TELEGRAM_SESSION_STRING."

    try:
        for raw in channels:
            name = _normalize_channel(raw)
            if not name:
                continue
            try:
                entity = await client.get_entity(name)
            except (UsernameInvalidError, ChannelInvalidError, ValueError) as e:
                err_parts.append(f"{name}: not found ({e})")
                continue
            except ChannelPrivateError:
                err_parts.append(f"{name}: private or no access — join with this account first")
                continue

            async for msg in client.iter_messages(entity, limit=limit_per_channel):
                if not msg or not getattr(msg, "message", None):
                    continue
                text = (msg.message or "").strip()
                if not text:
                    continue
                dt = msg.date
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                else:
                    dt = dt.astimezone(timezone.utc)
                out.append(
                    RawPost(
                        channel=name,
                        message_id=int(msg.id),
                        date_iso=dt.isoformat(),
                        text=text,
                        views=int(msg.views) if msg.views is not None else None,
                    )
                )
    finally:
        await client.disconnect()

    err = "; ".join(err_parts) if err_parts else None
    return out, err


def resolve_channels(request_channels: list[str]) -> list[str]:
    normalized = [_normalize_channel(c) for c in request_channels if _normalize_channel(c)]
    if normalized:
        return list(dict.fromkeys(normalized))
    defaults = [
        _normalize_channel(x)
        for x in settings.default_channels.split(",")
        if _normalize_channel(x)
    ]
    return list(dict.fromkeys(defaults))
