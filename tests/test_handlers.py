from unittest.mock import AsyncMock, MagicMock

import pytest
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message

from app.bff_client import BffClientError, LinkedUser
from app.config import Settings
from app.handlers.start import (
    handle_accept_terms,
    handle_back_to_start,
    handle_link_account,
    handle_refresh_status,
    handle_show_terms,
    handle_start_command,
)
from app.texts import (
    LINK_ACCOUNT_WEB_TEXT,
    REGISTER_WEB_TEXT,
    START_BFF_UNAVAILABLE_TEXT,
    START_TEXT,
    TERMS_TEXT,
    linked_account_text,
)


@pytest.fixture
def settings() -> Settings:
    return Settings(
        bot_token="123456:TEST_TOKEN",
        bff_base_url="http://localhost:8080/api/v1",
        bot_api_key="test-key",
        ui_base_url="https://archengine.local",
        terms_of_use_url="https://archengine.local/terms",
        privacy_policy_url="https://archengine.local/privacy",
    )


@pytest.fixture
def fsm_context() -> FSMContext:
    storage = MemoryStorage()
    key = StorageKey(bot_id=1, chat_id=100, user_id=200)
    return FSMContext(storage=storage, key=key)


def _make_message(user_id: int = 200) -> MagicMock:
    message = MagicMock(spec=Message)
    message.text = "/start"
    message.from_user = MagicMock()
    message.from_user.id = user_id
    message.answer = AsyncMock()
    message.edit_text = AsyncMock()
    return message


def _make_callback(user_id: int = 200) -> MagicMock:
    callback = MagicMock()
    callback.from_user = MagicMock()
    callback.from_user.id = user_id
    callback.message = _make_message(user_id=user_id)
    callback.answer = AsyncMock()
    return callback


async def test_start_command_for_unlinked_user(
    fsm_context: FSMContext,
    settings: Settings,
) -> None:
    bff_client = MagicMock()
    bff_client.get_linked_user = AsyncMock(return_value=None)
    message = _make_message()

    await handle_start_command(
        message=message,
        state=fsm_context,
        settings=settings,
        bff_client=bff_client,
    )

    bff_client.get_linked_user.assert_awaited_once_with(200)
    kwargs = message.answer.await_args.kwargs
    assert kwargs["text"] == START_TEXT
    assert len(kwargs["reply_markup"].inline_keyboard) == 4


async def test_start_command_for_linked_user(
    fsm_context: FSMContext,
    settings: Settings,
) -> None:
    linked = LinkedUser(id="uuid-1", email="user@archengine.io", username="arch", email_verified=True)
    bff_client = MagicMock()
    bff_client.get_linked_user = AsyncMock(return_value=linked)
    message = _make_message()

    await handle_start_command(
        message=message,
        state=fsm_context,
        settings=settings,
        bff_client=bff_client,
    )

    kwargs = message.answer.await_args.kwargs
    assert kwargs["text"] == linked_account_text(linked)
    assert kwargs["reply_markup"].inline_keyboard[0][0].url == settings.web_app_url


async def test_start_command_handles_bff_error_gracefully(
    fsm_context: FSMContext,
    settings: Settings,
) -> None:
    bff_client = MagicMock()
    bff_client.get_linked_user = AsyncMock(side_effect=BffClientError("down"))
    message = _make_message()

    await handle_start_command(
        message=message,
        state=fsm_context,
        settings=settings,
        bff_client=bff_client,
    )

    assert message.answer.await_args.kwargs["text"] == START_BFF_UNAVAILABLE_TEXT


async def test_register_terms_accept_and_back_flow(
    fsm_context: FSMContext,
    settings: Settings,
) -> None:
    terms_cb = _make_callback()
    await handle_show_terms(callback=terms_cb, state=fsm_context, settings=settings)
    assert terms_cb.message.edit_text.await_args.kwargs["text"] == TERMS_TEXT

    accept_cb = _make_callback()
    await handle_accept_terms(callback=accept_cb, state=fsm_context, settings=settings)
    assert accept_cb.message.edit_text.await_args.kwargs["text"] == REGISTER_WEB_TEXT
    markup = accept_cb.message.edit_text.await_args.kwargs["reply_markup"]
    assert markup.inline_keyboard[0][0].url == settings.register_link_url

    back_start_cb = _make_callback()
    await handle_back_to_start(callback=back_start_cb, state=fsm_context, settings=settings)
    assert back_start_cb.message.edit_text.await_args.kwargs["text"] == START_TEXT


async def test_link_account_callback_and_refresh_status(
    fsm_context: FSMContext,
    settings: Settings,
) -> None:
    link_cb = _make_callback()
    await handle_link_account(callback=link_cb, state=fsm_context, settings=settings)
    assert link_cb.message.edit_text.await_args.kwargs["text"] == LINK_ACCOUNT_WEB_TEXT
    assert link_cb.message.edit_text.await_args.kwargs["reply_markup"].inline_keyboard[0][0].url == settings.login_link_url

    linked = LinkedUser(id="uuid-2", email="linked@archengine.io", username="pro", email_verified=False)
    bff_client = MagicMock()
    bff_client.get_linked_user = AsyncMock(return_value=linked)
    refresh_cb = _make_callback()

    await handle_refresh_status(
        callback=refresh_cb,
        state=fsm_context,
        settings=settings,
        bff_client=bff_client,
    )

    assert refresh_cb.message.edit_text.await_args.kwargs["text"] == linked_account_text(linked)
    refresh_cb.answer.assert_awaited_once_with("Telegram account is linked!")
