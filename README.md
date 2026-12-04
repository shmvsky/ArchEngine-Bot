# ArchEngine Telegram Bot

Telegram bot built with Python and `aiogram` 3, integrated with ArchEngine BFF and Web UI (`oauth.telegram.org` linking flow).

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
```

Copy `.env.example` to `.env` and configure:
- `BOT_TOKEN` — Telegram Bot token from `@BotFather`
- `BFF_BASE_URL` — ArchEngine BFF base URL (e.g. `http://localhost:8080/api/v1`)
- `BOT_API_KEY` — shared key matching `TELEGRAM_BOT_API_KEY` in BFF
- `UI_BASE_URL` — public Web UI URL registered in `@BotFather` (`/setdomain`) for `oauth.telegram.org`

```bash
copy .env.example .env
```

## Run

```bash
python -m app.main
```

## Tests

```bash
pytest
```
