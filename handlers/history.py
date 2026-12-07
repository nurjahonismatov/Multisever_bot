"""
Download history handler.
"""

from aiogram import Router, F
from aiogram.types import Message

from database.queries import get_user_language, get_user_downloads
from locales import get_text
from utils.logger import get_logger

logger = get_logger(__name__)
router = Router(name="history")


@router.message(F.text.in_([
    "📥 Download History", "📥 Yuklash tarixi", "📥 История загрузок"
]))
async def show_history(message: Message):
    lang = await get_user_language(message.from_user.id)
    downloads = await get_user_downloads(message.from_user.id, limit=10)

    if not downloads:
        await message.answer(get_text("history_empty", lang))
        return

    lines = [get_text("history_title", lang)]
    for d in downloads:
        date = (d.get("created_at") or "")[:16].replace("T", " ")
        lines.append(
            get_text(
                "history_item",
                lang,
                platform=d.get("platform", "?"),
                type=d.get("media_type", "?"),
                status=d.get("status", "?"),
                date=date
            )
        )
    await message.answer("\n".join(lines))
