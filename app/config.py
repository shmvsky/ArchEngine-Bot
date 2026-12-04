from functools import lru_cache

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables or `.env`."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    bot_token: str
    bff_base_url: AnyHttpUrl = "http://localhost:8080/api/v1"
    bot_api_key: str = "dev-bot-api-key"
    ui_base_url: AnyHttpUrl = "https://archengine.local"
    terms_of_use_url: AnyHttpUrl = "https://archengine.local/terms"
    privacy_policy_url: AnyHttpUrl = "https://archengine.local/privacy"
    log_level: str = "INFO"

    @field_validator("bot_token")
    @classmethod
    def validate_bot_token(cls, value: str) -> str:
        token = value.strip()
        if not token or token == "your_telegram_bot_token_here":
            raise ValueError("BOT_TOKEN must be set to a valid Telegram bot token.")
        return token

    @property
    def ui_origin(self) -> str:
        return str(self.ui_base_url).rstrip("/")

    @property
    def login_link_url(self) -> str:
        return f"{self.ui_origin}/login?action=link-telegram"

    @property
    def register_link_url(self) -> str:
        return f"{self.ui_origin}/register?action=link-telegram"

    @property
    def web_app_url(self) -> str:
        return f"{self.ui_origin}/convert"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()
