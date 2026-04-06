#!/usr/bin/env python3
"""One-off login: prints TELEGRAM_SESSION_STRING for .env"""

import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Repo root / backend on path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from telethon import TelegramClient  # noqa: E402
from telethon.sessions import StringSession  # noqa: E402

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


async def main() -> None:
    api_id = os.getenv("TELEGRAM_API_ID")
    api_hash = os.getenv("TELEGRAM_API_HASH")
    if not api_id or not api_hash:
        print("Set TELEGRAM_API_ID and TELEGRAM_API_HASH in .env first.")
        sys.exit(1)

    client = TelegramClient(StringSession(), int(api_id), api_hash)
    await client.start()
    session_string = client.session.save()
    await client.disconnect()
    print("\nAdd this line to your .env:\n")
    print(f"TELEGRAM_SESSION_STRING={session_string}\n")


if __name__ == "__main__":
    asyncio.run(main())
