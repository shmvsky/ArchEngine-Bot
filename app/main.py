import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from app.bff_client import BffClient
from app.config import Settings, get_settings
from app.handlers import build_root_router


def create_bff_client(settings: Settings) -> BffClient:
    """Create BFF HTTP client from application settings."""
    return BffClient(
        base_url=str(settings.bff_base_url),
        api_key=settings.bot_api_key,
    )


def create_dispatcher(settings: Settings, bff_client: BffClient | None = None) -> Dispatcher:
    """Create and configure the aiogram Dispatcher with all routers."""
    client = bff_client or create_bff_client(settings)
    dispatcher = Dispatcher(
        storage=MemoryStorage(),
        settings=settings,
        bff_client=client,
    )
    dispatcher.include_router(build_root_router())
    return dispatcher


def create_bot(settings: Settings) -> Bot:
    """Create the configured aiogram Bot instance."""
    return Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


async def run() -> None:
    """Load settings and start long polling."""
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    bot = create_bot(settings)
    bff_client = create_bff_client(settings)
    dispatcher = create_dispatcher(settings, bff_client=bff_client)

    try:
        await dispatcher.start_polling(bot)
    finally:
        await bff_client.close()
        await bot.session.close()


def main() -> None:
    """Synchronous CLI entrypoint."""
    asyncio.run(run())


if __name__ == "__main__":
    main()
