"""
Admin panel handlers.
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import settings
from database.queries import (
    get_user_language, get_total_users, get_active_users,
    get_download_stats, get_recent_activity
)
from keyboards.inline import admin_keyboard
from locales import get_text
from utils.logger import get_logger

logger = get_logger(__name__)
router = Router(name="admin")


class AdminStates(StatesGroup):
    waiting_broadcast = State()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids_list


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    lang = await get_user_language(message.from_user.id)
    if not is_admin(message.from_user.id):
        await message.answer(get_text("admin_denied", lang))
        return

    stats = await get_download_stats()
    total_users = await get_total_users()
    active = await get_active_users(7)

    text = get_text(
        "admin_panel",
        lang,
        total_users=total_users,
        active_users=active,
        total_downloads=stats["total"],
        videos=stats["video"],
        music=stats["music"],
        photos=stats["photo"],
    )
    await message.answer(text, reply_markup=admin_keyboard(lang))


@router.callback_query(F.data == "admin:stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Access denied", show_alert=True)
        return
    lang = await get_user_language(callback.from_user.id)
    stats = await get_download_stats()
    total_users = await get_total_users()
    active = await get_active_users(7)

    platforms = "\n".join(f"  • {k}: {v}" for k, v in stats.get("platforms", {}).items()) or "  —"
    text = get_text(
        "admin_panel",
        lang,
        total_users=total_users,
        active_users=active,
        total_downloads=stats["total"],
        videos=stats["video"],
        music=stats["music"],
        photos=stats["photo"],
    )
    text += f"\n\n📊 Platforms:\n{platforms}"
    await callback.message.edit_text(text, reply_markup=admin_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "admin:recent")
async def admin_recent(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Access denied", show_alert=True)
        return
    lang = await get_user_language(callback.from_user.id)
    recent = await get_recent_activity(15)
    if not recent:
        await callback.message.edit_text("No recent activity.", reply_markup=admin_keyboard(lang))
        await callback.answer()
        return

    lines = ["📋 Recent activity:\n"]
    for r in recent:
        user = r.get("username") or r.get("full_name") or r.get("user_id")
        date = (r.get("created_at") or "")[:16]
        lines.append(f"• {user} | {r.get('platform')} | {r.get('media_type')} | {r.get('status')} | {date}")
    await callback.message.edit_text("\n".join(lines)[:4000], reply_markup=admin_keyboard(lang))
    await callback.answer()


@router.callback_query(F.data == "admin:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Access denied", show_alert=True)
        return
    lang = await get_user_language(callback.from_user.id)
    await state.set_state(AdminStates.waiting_broadcast)
    await callback.message.edit_text(get_text("broadcast_ask", lang))
    await callback.answer()


@router.message(AdminStates.waiting_broadcast)
async def admin_broadcast_send(message: Message, state: FSMContext, bot: Bot):
    if not is_admin(message.from_user.id):
        await state.clear()
        return
    lang = await get_user_language(message.from_user.id)
    await state.clear()

    # Simple broadcast to all users (basic implementation)
    from database.database import db
    rows = await db.fetchall("SELECT user_id FROM users WHERE is_active = 1")
    count = 0
    for row in rows:
        try:
            await bot.send_message(row["user_id"], message.text)
            count += 1
        except Exception:
            pass
    await message.answer(get_text("broadcast_done", lang, count=count))


@router.callback_query(F.data == "admin:back")
async def admin_back(callback: CallbackQuery):
    lang = await get_user_language(callback.from_user.id)
    await callback.message.delete()
    await callback.answer()
