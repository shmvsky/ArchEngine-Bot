import pytest
from pydantic import ValidationError

from app.config import Settings
from app.main import create_bot, create_bff_client, create_dispatcher


def test_settings_rejects_placeholder_or_blank_bot_token() -> None:
    with pytest.raises(ValidationError):
        Settings(bot_token="your_telegram_bot_token_here")

    with pytest.raises(ValidationError):
        Settings(bot_token="   ")


def test_settings_rejects_invalid_urls() -> None:
    with pytest.raises(ValidationError):
        Settings(
            bot_token="123456:TEST_TOKEN",
            terms_of_use_url="not-a-url",
        )


def test_settings_builds_variant_a_urls() -> None:
    settings = Settings(
        bot_token="123456:TEST_TOKEN",
        ui_base_url="https://archengine.local/",
    )

    assert settings.login_link_url == "https://archengine.local/login?action=link-telegram"
    assert settings.register_link_url == "https://archengine.local/register?action=link-telegram"
    assert settings.web_app_url == "https://archengine.local/convert"


def test_create_dispatcher_bot_and_bff_client() -> None:
    settings = Settings(bot_token="123456:TEST_TOKEN")
    bff_client = create_bff_client(settings)
    dispatcher = create_dispatcher(settings, bff_client=bff_client)
    bot = create_bot(settings)

    assert dispatcher["settings"] is settings
    assert dispatcher["bff_client"] is bff_client
    assert bot.token == "123456:TEST_TOKEN"
