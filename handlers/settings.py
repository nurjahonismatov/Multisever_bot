"""
Settings and about handlers.
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from database.queries import get_user_language
from keyboards.main_menu import main_menu_keyboard
from keyboards.inline import settings_keyboard
from keyboards.languages import language_keyboard
from locales import get_text
from utils.logger import get_logger

logger = get_logger(__name__)
router = Router(name="settings")


@router.message(F.text.in_([
    "⚙️ Settings", "⚙️ Sozlamalar", "⚙️ Настройки"
]))
async def show_settings(message: Message):
    lang = await get_user_language(message.from_user.id)
    lang_name = {"uz": "O'zbekcha", "en": "English", "ru": "Русский"}.get(lang, lang)
    await message.answer(
        get_text("settings_title", lang, lang=lang_name),
        reply_markup=settings_keyboard(lang)
    )


@router.callback_query(F.data == "settings:change_lang")
async def change_language(callback: CallbackQuery):
    lang = await get_user_language(callback.from_user.id)
    await callback.message.edit_text(
        get_text("select_language", lang),
        reply_markup=language_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "settings:back")
async def settings_back(callback: CallbackQuery):
    lang = await get_user_language(callback.from_user.id)
    await callback.message.delete()
    await callback.message.answer(
        get_text("main_menu", lang),
        reply_markup=main_menu_keyboard(lang)
    )
    await callback.answer()


@router.message(F.text.in_([
    "ℹ️ About Bot", "ℹ️ Bot haqida", "ℹ️ О боте"
]))
async def show_about(message: Message):
    lang = await get_user_language(message.from_user.id)
    await message.answer(get_text("about_text", lang))


@router.message(F.text.in_([
    "🌐 Supported Platforms", "🌐 Qo'llab-quvvatlanadigan platformalar", "🌐 Поддерживаемые платформы"
]))
async def show_platforms(message: Message):
    lang = await get_user_language(message.from_user.id)
    await message.answer(get_text("platforms_info", lang))
