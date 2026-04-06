from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

_backend = Path(__file__).resolve().parents[1]
_root = Path(__file__).resolve().parents[2]
load_dotenv(_backend / ".env")
load_dotenv(_root / ".env")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    telegram_api_id: int | None = None
    telegram_api_hash: str | None = None
    telegram_session_string: str | None = None
    openai_api_key: str | None = None
    default_channels: str = ""


settings = Settings()
