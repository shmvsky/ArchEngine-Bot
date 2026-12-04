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


def test_start_keyboard_layout() -> None:
    kb = start_keyboard("https://example.com/login?action=link-telegram")

    assert len(kb.inline_keyboard) == 4
    assert kb.inline_keyboard[0][0].text == "Link account"
    assert kb.inline_keyboard[0][0].callback_data == CB_LINK_ACCOUNT
    assert kb.inline_keyboard[1][0].text == "Register"
    assert kb.inline_keyboard[1][0].callback_data == CB_REGISTER
    assert kb.inline_keyboard[2][0].text == "Link account"
    assert kb.inline_keyboard[2][0].url == "https://example.com/login?action=link-telegram"
    assert kb.inline_keyboard[3][0].callback_data == CB_REFRESH_STATUS


def test_terms_keyboard_layout() -> None:
    kb = terms_keyboard(
        terms_of_use_url="https://example.com/terms",
        privacy_policy_url="https://example.com/privacy",
    )

    assert len(kb.inline_keyboard) == 3
    assert len(kb.inline_keyboard[0]) == 2
    assert kb.inline_keyboard[0][0].text == "Terms of Use"
    assert kb.inline_keyboard[0][0].url == "https://example.com/terms"
    assert kb.inline_keyboard[0][1].text == "Privacy Policy"
    assert kb.inline_keyboard[0][1].url == "https://example.com/privacy"
    assert kb.inline_keyboard[1][0].text == "I Accept"
    assert kb.inline_keyboard[1][0].callback_data == CB_ACCEPT_TERMS
    assert kb.inline_keyboard[2][0].text == "Back"
    assert kb.inline_keyboard[2][0].callback_data == CB_BACK_TO_START


def test_web_redirect_and_linked_keyboards() -> None:
    reg_kb = register_web_keyboard("https://example.com/register?action=link-telegram")
    assert reg_kb.inline_keyboard[0][0].url == "https://example.com/register?action=link-telegram"
    assert reg_kb.inline_keyboard[1][0].callback_data == CB_REFRESH_STATUS
    assert reg_kb.inline_keyboard[2][0].callback_data == CB_BACK_TO_TERMS

    link_kb = link_account_keyboard("https://example.com/login?action=link-telegram")
    assert link_kb.inline_keyboard[0][0].url == "https://example.com/login?action=link-telegram"
    assert link_kb.inline_keyboard[1][0].callback_data == CB_REFRESH_STATUS
    assert link_kb.inline_keyboard[2][0].callback_data == CB_BACK_TO_START

    linked_kb = linked_keyboard("https://example.com/convert")
    assert linked_kb.inline_keyboard[0][0].url == "https://example.com/convert"
    assert linked_kb.inline_keyboard[1][0].callback_data == CB_REFRESH_STATUS
