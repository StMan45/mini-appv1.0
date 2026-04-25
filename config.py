from dataclasses import dataclass
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    openrouter_api_key: str
    ai_model: str = "openai/gpt-4o-mini"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    app_name: str = "SMM Assistant Telegram Bot"
    max_history_messages: int = 12
    database_url: str = "sqlite:///./data/app.db"
    mini_app_url: str = ""
    backend_cors_origins: str = "*"
    dev_telegram_user_id: int = 0


def get_settings() -> Settings:
    telegram_bot_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    openrouter_api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    ai_model = os.getenv("AI_MODEL", "openai/gpt-4o-mini").strip()
    openrouter_base_url = os.getenv(
        "OPENROUTER_BASE_URL",
        "https://openrouter.ai/api/v1",
    ).strip()
    app_name = os.getenv("APP_NAME", "SMM Assistant Telegram Bot").strip()
    max_history_messages = int(os.getenv("MAX_HISTORY_MESSAGES", "12"))
    database_url = os.getenv("DATABASE_URL", "sqlite:///./data/app.db").strip()
    mini_app_url = os.getenv("MINI_APP_URL", "").strip()
    backend_cors_origins = os.getenv("BACKEND_CORS_ORIGINS", "*").strip()
    dev_telegram_user_id = int(os.getenv("DEV_TELEGRAM_USER_ID", "0"))

    if not telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")
    if not openrouter_api_key:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    return Settings(
        telegram_bot_token=telegram_bot_token,
        openrouter_api_key=openrouter_api_key,
        ai_model=ai_model,
        openrouter_base_url=openrouter_base_url,
        app_name=app_name,
        max_history_messages=max_history_messages,
        database_url=database_url,
        mini_app_url=mini_app_url,
        backend_cors_origins=backend_cors_origins,
        dev_telegram_user_id=dev_telegram_user_id,
    )
