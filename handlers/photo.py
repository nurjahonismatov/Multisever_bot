"""
Photo download handler.
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, FSInputFile, InputMediaPhoto
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.queries import get_user_language, add_download, update_download_status
from keyboards.main_menu import main_menu_keyboard, cancel_keyboard
from locales import get_text
from services.photo_service import download_photos_service
from utils.validators import validate_media_url
from utils.cleanup import cleanup_file
from utils.logger import get_logger
from config import settings

logger = get_logger(__name__)
router = Router(name="photo")


class PhotoStates(StatesGroup):
    waiting_url = State()


@router.message(F.text.in_([
    "📸 Download Photo", "📸 Rasm yuklash", "📸 Скачать фото"
]))
async def start_photo_download(message: Message, state: FSMContext):
    lang = await get_user_language(message.from_user.id)
    await state.set_state(PhotoStates.waiting_url)
    await message.answer(
        get_text("ask_photo_url", lang),
        reply_markup=cancel_keyboard(lang)
    )


@router.message(PhotoStates.waiting_url, F.text)
async def process_photo_url(message: Message, state: FSMContext, bot: Bot):
    lang = await get_user_language(message.from_user.id)
    text = message.text.strip()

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
        media_type="photo",
        url=text,
        status="pending"
    )

    try:
        await status_msg.edit_text(get_text("downloading", lang))
        result = await download_photos_service(text, message.from_user.id)

        filepaths = result.get("filepaths") or []
        if not result.get("success") or not filepaths:
            error = result.get("error", "generic")
            key = {
                "private_media": "error_private_media",
                "unsupported": "error_unsupported_platform",
                "no_media": "error_no_media",
            }.get(error, "error_generic")
            await status_msg.edit_text(get_text(key, lang))
            await update_download_status(download_id, "failed")
            await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
            return

        # Filter by size
        valid_paths = []
        total_size = 0
        for fp in filepaths:
            from pathlib import Path
            p = Path(fp)
            if p.exists():
                size = p.stat().st_size
                if size <= settings.max_file_size_bytes:
                    valid_paths.append(fp)
                    total_size += size
                else:
                    cleanup_file(fp)

        if not valid_paths:
            await status_msg.edit_text(
                get_text("error_file_too_large", lang, max_mb=settings.MAX_FILE_SIZE_MB)
            )
            await update_download_status(download_id, "failed")
            await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
            return

        await status_msg.edit_text(get_text("uploading", lang))

        # Send as media group if multiple, else single photo
        if len(valid_paths) == 1:
            photo = FSInputFile(valid_paths[0])
            await bot.send_photo(
                chat_id=message.chat.id,
                photo=photo,
                caption=f"📸 1 photo\n📦 {total_size / (1024*1024):.1f} MB"
            )
        else:
            media = []
            for i, fp in enumerate(valid_paths[:10]):  # Telegram limit ~10
                media.append(InputMediaPhoto(
                    media=FSInputFile(fp),
                    caption=f"📸 {len(valid_paths)} photos" if i == 0 else None
                ))
            await bot.send_media_group(chat_id=message.chat.id, media=media)

        await status_msg.delete()
        await update_download_status(download_id, "success", total_size)
        for fp in valid_paths:
            cleanup_file(fp)
        await message.answer(
            get_text("download_success", lang) + f"\n📸 {len(valid_paths)}",
            reply_markup=main_menu_keyboard(lang)
        )

    except Exception as e:
        logger.exception(f"Photo handler error: {e}")
        await status_msg.edit_text(get_text("error_generic", lang))
        await update_download_status(download_id, "failed")
        await message.answer(get_text("main_menu", lang), reply_markup=main_menu_keyboard(lang))
