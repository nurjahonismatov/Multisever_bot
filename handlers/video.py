"""
Video download handler.
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.queries import get_user_language, add_download, update_download_status
from keyboards.main_menu import main_menu_keyboard, cancel_keyboard
from locales import get_text
from services.video_service import download_video
from utils.validators import validate_media_url
from utils.cleanup import cleanup_file
from utils.logger import get_logger
from config import settings

logger = get_logger(__name__)
router = Router(name="video")


class VideoStates(StatesGroup):
    waiting_url = State()


@router.message(F.text.in_([
    "🎬 Download Video", "🎬 Video yuklash", "🎬 Скачать видео"
]))
async def start_video_download(message: Message, state: FSMContext):
    """User selected Video Download."""
    lang = await get_user_language(message.from_user.id)
    await state.set_state(VideoStates.waiting_url)
    await message.answer(
        get_text("ask_video_url", lang),
        reply_markup=cancel_keyboard(lang)
    )


@router.message(VideoStates.waiting_url, F.text)
async def process_video_url(message: Message, state: FSMContext, bot: Bot):
    """Process the video URL."""
    lang = await get_user_language(message.from_user.id)
    text = message.text.strip()

    # Cancel
    if text in ["❌ Cancel", "❌ Bekor qilish", "❌ Отмена"]:
        await state.clear()
        await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
        return

    valid, platform, error_key = validate_media_url(text)
    if not valid:
        await message.answer(get_text(error_key or "error_invalid_url", lang))
        return

    await state.clear()
    status_msg = await message.answer(get_text("processing", lang))

    download_id = await add_download(
        user_id=message.from_user.id,
        platform=platform or "unknown",
        media_type="video",
        url=text,
        status="pending"
    )

    try:
        await status_msg.edit_text(get_text("downloading", lang))
        result = await download_video(text, message.from_user.id)

        if not result.get("success") or not result.get("filepath"):
            error = result.get("error", "generic")
            key = {
                "private_media": "error_private_media",
                "unsupported": "error_unsupported_platform",
                "no_media": "error_no_media",
                "download_failed": "download_failed",
            }.get(error, "error_generic")
            await status_msg.edit_text(get_text(key, lang))
            await update_download_status(download_id, "failed")
            await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
            return

        filepath = result["filepath"]
        filesize = result.get("filesize", 0)

        if filesize > settings.max_file_size_bytes:
            await status_msg.edit_text(
                get_text("error_file_too_large", lang, max_mb=settings.MAX_FILE_SIZE_MB)
            )
            cleanup_file(filepath)
            await update_download_status(download_id, "failed", filesize)
            await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
            return

        await status_msg.edit_text(get_text("uploading", lang))
        video_file = FSInputFile(filepath)
        caption = f"✅ {result.get('title', 'Video')[:100]}\n📦 {filesize / (1024*1024):.1f} MB"
        await bot.send_video(
            chat_id=message.chat.id,
            video=video_file,
            caption=caption,
            supports_streaming=True
        )
        await status_msg.delete()
        await update_download_status(download_id, "success", filesize)
        cleanup_file(filepath)
        await message.answer(get_text("download_success", lang), reply_markup=main_menu_keyboard(lang))

    except Exception as e:
        logger.exception(f"Video handler error: {e}")
        await status_msg.edit_text(get_text("error_generic", lang))
        await update_download_status(download_id, "failed")
        await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
