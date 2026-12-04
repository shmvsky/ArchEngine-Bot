from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.bff_client import BffClient, BffClientError
from app.config import Settings
from app.keyboards import (
    CB_ACCEPT_TERMS,
    CB_BACK_TO_START,
    CB_BACK_TO_TERMS,
    CB_LINK_ACCOUNT,
    CB_REFRESH_STATUS,
    CB_REGISTER,
    link_account_keyboard,
    linked_keyboard,
    register_web_keyboard,
    start_keyboard,
    terms_keyboard,
)
from app.texts import (
    LINK_ACCOUNT_WEB_TEXT,
    REGISTER_WEB_TEXT,
    START_BFF_UNAVAILABLE_TEXT,
    START_TEXT,
    TERMS_TEXT,
    linked_account_text,
)

router = Router(name="start")


async def _show_screen(
    callback: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup,
    alert_text: str | None = None,
) -> None:
    """Update the current bot message in place and acknowledge the callback."""
    message = callback.message
    if isinstance(message, Message):
        try:
            await message.edit_text(text=text, reply_markup=reply_markup)
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc).lower():
                await message.answer(text=text, reply_markup=reply_markup)
    await callback.answer(alert_text)


@router.message(CommandStart())
async def handle_start_command(
    message: Message,
    state: FSMContext,
    settings: Settings,
    bff_client: BffClient,
) -> None:
    """Check whether the user's Telegram is linked in BFF and render the initial screen."""
    await state.clear()

    telegram_id = message.from_user.id if message.from_user else None
    if telegram_id is not None:
        try:
            linked_user = await bff_client.get_linked_user(telegram_id)
        except BffClientError:
            await message.answer(
                text=START_BFF_UNAVAILABLE_TEXT,
                reply_markup=start_keyboard(settings.login_link_url),
            )
            return

        if linked_user is not None:
            await message.answer(
                text=linked_account_text(linked_user),
                reply_markup=linked_keyboard(settings.web_app_url),
            )
            return

    await message.answer(
        text=START_TEXT,
        reply_markup=start_keyboard(settings.login_link_url),
    )


@router.callback_query(F.data == CB_BACK_TO_START)
async def handle_back_to_start(
    callback: CallbackQuery,
    state: FSMContext,
    settings: Settings,
) -> None:
    """Return to the unlinked `/start` screen."""
    await state.clear()
    await _show_screen(
        callback=callback,
        text=START_TEXT,
        reply_markup=start_keyboard(settings.login_link_url),
    )


@router.callback_query(F.data == CB_LINK_ACCOUNT)
async def handle_link_account(
    callback: CallbackQuery,
    state: FSMContext,
    settings: Settings,
) -> None:
    """Direct an existing ArchEngine user to sign in and link via oauth.telegram.org."""
    await state.clear()
    await _show_screen(
        callback=callback,
        text=LINK_ACCOUNT_WEB_TEXT,
        reply_markup=link_account_keyboard(settings.login_link_url),
    )


@router.callback_query(F.data.in_({CB_REGISTER, CB_BACK_TO_TERMS}))
async def handle_show_terms(
    callback: CallbackQuery,
    state: FSMContext,
    settings: Settings,
) -> None:
    """Show Terms of Use and Privacy Policy acceptance screen."""
    await state.clear()
    await _show_screen(
        callback=callback,
        text=TERMS_TEXT,
        reply_markup=terms_keyboard(
            terms_of_use_url=str(settings.terms_of_use_url),
            privacy_policy_url=str(settings.privacy_policy_url),
        ),
    )


@router.callback_query(F.data == CB_ACCEPT_TERMS)
async def handle_accept_terms(
    callback: CallbackQuery,
    state: FSMContext,
    settings: Settings,
) -> None:
    """Redirect the user to web registration + Telegram OAuth linking (Variant A)."""
    await state.clear()
    await _show_screen(
        callback=callback,
        text=REGISTER_WEB_TEXT,
        reply_markup=register_web_keyboard(settings.register_link_url),
    )


@router.callback_query(F.data == CB_REFRESH_STATUS)
async def handle_refresh_status(
    callback: CallbackQuery,
    state: FSMContext,
    settings: Settings,
    bff_client: BffClient,
) -> None:
    """Re-check Telegram link status against BFF."""
    await state.clear()
    telegram_id = callback.from_user.id if callback.from_user else None
    if telegram_id is None:
        await callback.answer("Unable to determine Telegram user ID.", show_alert=True)
        return

    try:
        linked_user = await bff_client.get_linked_user(telegram_id)
    except BffClientError:
        await callback.answer(
            "ArchEngine server is temporarily unavailable. Please try again shortly.",
            show_alert=True,
        )
        return

    if linked_user is not None:
        await _show_screen(
            callback=callback,
            text=linked_account_text(linked_user),
            reply_markup=linked_keyboard(settings.web_app_url),
            alert_text="Telegram account is linked!",
        )
        return

    await _show_screen(
        callback=callback,
        text=START_TEXT,
        reply_markup=start_keyboard(settings.login_link_url),
        alert_text="Not linked yet. Complete sign-in/registration and link Telegram on your Profile page.",
    )
