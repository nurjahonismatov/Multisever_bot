"""
Language selection handlers.
"""

from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.filters import Command

from database.queries import get_or_create_user, set_user_language, get_user_language
from keyboards.languages import language_keyboard
from keyboards.main_menu import main_menu_keyboard
from locales import get_text, SUPPORTED_LANGUAGES
from utils.logger import get_logger

logger = get_logger(__name__)
router = Router(name="language")


@router.callback_query(F.data.startswith("lang:"))
async def process_language_selection(callback: CallbackQuery):
    """Handle language selection callback."""
    lang = callback.data.split(":")[1]
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"

    user = callback.from_user
    await get_or_create_user(user.id, user.username, user.full_name)
    await set_user_language(user.id, lang)

    await callback.message.edit_text(get_text("language_selected", lang))
    await callback.message.answer(
        get_text("main_menu", lang),
        reply_markup=main_menu_keyboard(lang)
    )
    await callback.answer()


@router.message(Command("language", "lang"))
async def cmd_language(message: Message):
    """Allow user to change language anytime."""
    user = message.from_user
    await get_or_create_user(user.id, user.username, user.full_name)
    lang = await get_user_language(user.id)
    await message.answer(
        get_text("select_language", lang),
        reply_markup=language_keyboard()
    )
