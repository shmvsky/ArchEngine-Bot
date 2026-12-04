from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

CB_LINK_ACCOUNT = "nav:link_account"
CB_REGISTER = "nav:register"
CB_ACCEPT_TERMS = "reg:accept_terms"
CB_REFRESH_STATUS = "nav:refresh_status"
CB_BACK_TO_START = "nav:back_start"
CB_BACK_TO_TERMS = "nav:back_terms"


def start_keyboard(login_link_url: str) -> InlineKeyboardMarkup:
    """Build the `/start` screen inline keyboard for unlinked users."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Link account", callback_data=CB_LINK_ACCOUNT)],
            [InlineKeyboardButton(text="Register", callback_data=CB_REGISTER)],
            [InlineKeyboardButton(text="Link account", url=login_link_url)],
            [InlineKeyboardButton(text="🔄 Check status", callback_data=CB_REFRESH_STATUS)],
        ]
    )


def link_account_keyboard(login_link_url: str) -> InlineKeyboardMarkup:
    """Build keyboard guiding existing users to sign in and link via oauth.telegram.org."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Open ArchEngine Login", url=login_link_url)],
            [InlineKeyboardButton(text="🔄 Check status", callback_data=CB_REFRESH_STATUS)],
            [InlineKeyboardButton(text="Back", callback_data=CB_BACK_TO_START)],
        ]
    )


def terms_keyboard(
    terms_of_use_url: str,
    privacy_policy_url: str,
) -> InlineKeyboardMarkup:
    """Build the Terms of Use and Privacy Policy inline keyboard."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Terms of Use", url=terms_of_use_url),
                InlineKeyboardButton(text="Privacy Policy", url=privacy_policy_url),
            ],
            [InlineKeyboardButton(text="I Accept", callback_data=CB_ACCEPT_TERMS)],
            [InlineKeyboardButton(text="Back", callback_data=CB_BACK_TO_START)],
        ]
    )


def register_web_keyboard(register_link_url: str) -> InlineKeyboardMarkup:
    """Build keyboard redirecting the user to `/register?action=link-telegram`."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Register on ArchEngine", url=register_link_url)],
            [InlineKeyboardButton(text="🔄 I completed registration", callback_data=CB_REFRESH_STATUS)],
            [InlineKeyboardButton(text="Back", callback_data=CB_BACK_TO_TERMS)],
        ]
    )


def linked_keyboard(web_app_url: str) -> InlineKeyboardMarkup:
    """Build the main menu keyboard for linked ArchEngine users."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Open ArchEngine", url=web_app_url)],
            [InlineKeyboardButton(text="🔄 Refresh status", callback_data=CB_REFRESH_STATUS)],
        ]
    )
