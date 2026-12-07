"""
Inline keyboards for settings and admin.
"""

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from locales import get_text


def settings_keyboard(lang: str = "en") -> InlineKeyboardMarkup:
    """Settings inline keyboard."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text=get_text("btn_change_lang", lang),
            callback_data="settings:change_lang"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text=get_text("btn_back", lang),
            callback_data="settings:back"
        )
    )
    return builder.as_markup()


def admin_keyboard(lang: str = "en") -> InlineKeyboardMarkup:
    """Admin panel inline keyboard."""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="📊 Stats", callback_data="admin:stats"),
        InlineKeyboardButton(text="📢 Broadcast", callback_data="admin:broadcast"),
    )
    builder.row(
        InlineKeyboardButton(text="📋 Recent", callback_data="admin:recent"),
    )
    builder.row(
        InlineKeyboardButton(text=get_text("btn_back", lang), callback_data="admin:back"),
    )
    return builder.as_markup()
