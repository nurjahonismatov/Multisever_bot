"""
Start and main menu handlers.
"""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command

from database.queries import get_or_create_user, get_user_language
from keyboards.languages import language_keyboard
from keyboards.main_menu import main_menu_keyboard
from locales import get_text
from utils.logger import get_logger

logger = get_logger(__name__)
router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message):
    """Handle /start command. Ask for language on first use or show menu."""
    user = message.from_user
    db_user = await get_or_create_user(user.id, user.username, user.full_name)

    # If language is still default and this is effectively first interaction,
    # we always offer language selection for clarity.
    lang = db_user.get("language", "en")

    # Always show language selection on /start for better UX
    await message.answer(
        get_text("start_welcome", lang),
        reply_markup=language_keyboard()
    )


@router.message(Command("menu", "help"))
async def cmd_menu(message: Message):
    """Show main menu."""
    user = message.from_user
    await get_or_create_user(user.id, user.username, user.full_name)
    lang = await get_user_language(user.id)
    await message.answer(
        get_text("main_menu", lang),
        reply_markup=main_menu_keyboard(lang)
    )
