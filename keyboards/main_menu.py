"""
Main menu and reply keyboards.
"""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from locales import get_text


def main_menu_keyboard(lang: str = "en") -> ReplyKeyboardMarkup:
    """Main reply keyboard."""
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text=get_text("btn_video", lang)),
        KeyboardButton(text=get_text("btn_music", lang)),
    )
    builder.row(
        KeyboardButton(text=get_text("btn_photo", lang)),
    )
    builder.row(
        KeyboardButton(text=get_text("btn_platforms", lang)),
        KeyboardButton(text=get_text("btn_history", lang)),
    )
    builder.row(
        KeyboardButton(text=get_text("btn_settings", lang)),
        KeyboardButton(text=get_text("btn_about", lang)),
    )
    return builder.as_markup(resize_keyboard=True)


def cancel_keyboard(lang: str = "en") -> ReplyKeyboardMarkup:
    """Cancel button keyboard."""
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text=get_text("btn_cancel", lang)))
    return builder.as_markup(resize_keyboard=True)


def remove_keyboard() -> ReplyKeyboardRemove:
    return ReplyKeyboardRemove()
