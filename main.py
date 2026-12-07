"""
MultiSaver Bot - Main entry point.
Telegram media downloader for Instagram, TikTok, Pinterest, Snapchat.
"""

import asyncio
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import settings
from database.database import db
from utils.logger import get_logger
from utils.cleanup import cleanup_old_downloads

# Handlers
from handlers.start import router as start_router
from handlers.language import router as language_router
from handlers.video import router as video_router
from handlers.music import router as music_router
from handlers.photo import router as photo_router
from handlers.settings import router as settings_router
from handlers.history import router as history_router
from handlers.admin import router as admin_router

logger = get_logger(__name__)


async def on_startup(bot: Bot) -> None:
    """Actions on bot startup."""
    await db.connect()
    cleanup_old_downloads(max_age_hours=2)
    me = await bot.get_me()
    logger.info(f"Bot started: @{me.username} (id={me.id})")
    logger.info(f"Admins: {settings.admin_ids_list}")


async def on_shutdown(bot: Bot) -> None:
    """Actions on bot shutdown."""
    await db.close()
    logger.info("Bot stopped")


async def main() -> None:
    """Main function."""
    if not settings.BOT_TOKEN or settings.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("BOT_TOKEN is not set. Copy .env.example to .env and set your token.")
        sys.exit(1)

    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Register routers
    dp.include_router(start_router)
    dp.include_router(language_router)
    dp.include_router(video_router)
    dp.include_router(music_router)
    dp.include_router(photo_router)
    dp.include_router(settings_router)
    dp.include_router(history_router)
    dp.include_router(admin_router)

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    try:
        logger.info("Starting polling...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
