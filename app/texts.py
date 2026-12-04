import html

from app.bff_client import LinkedUser

START_TEXT = (
    "🔗 Link your Telegram account to your ArchEngine account or register to use the bot."
)

START_BFF_UNAVAILABLE_TEXT = (
    "🔗 Link your Telegram account to your ArchEngine account or register to use the bot.\n\n"
    "⚠️ Could not verify your current link status right now. You can still continue on the website or tap Check status."
)

TERMS_TEXT = (
    "📄 Terms of Use and Privacy Policy\n"
    "To continue registration, you must accept the terms of use and privacy policy.\n\n"
    "📎 Review the documents using the links above."
)

REGISTER_WEB_TEXT = (
    "🌐 Complete registration on ArchEngine\n\n"
    "1. Create your account on the website using the button below.\n"
    "2. After registration, confirm Telegram linking on your Profile page via oauth.telegram.org.\n"
    "3. Return here and tap <b>I completed registration</b>."
)

LINK_ACCOUNT_WEB_TEXT = (
    "🔗 Link your existing ArchEngine account\n\n"
    "1. Sign in on the website using the button below.\n"
    "2. Confirm Telegram linking on your Profile page via oauth.telegram.org.\n"
    "3. Return here and tap <b>Check status</b>."
)


def linked_account_text(user: LinkedUser) -> str:
    """Format the main screen for an already linked Telegram user."""
    display_name = html.escape(user.username or user.email)
    safe_email = html.escape(user.email)
    verification = "Verified" if user.email_verified else "Not verified"
    return (
        "✅ Your Telegram account is linked to ArchEngine!\n\n"
        f"👤 Account: <b>{display_name}</b>\n"
        f"📧 Email: <code>{safe_email}</code> ({verification})"
    )
