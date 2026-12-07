"""
Music / audio extraction service.
"""

from pathlib import Path
from typing import Dict, Any

from services.downloader import download_media
from services.media_processor import convert_to_mp3, is_ffmpeg_available
from utils.logger import get_logger
from utils.cleanup import cleanup_file

logger = get_logger(__name__)


async def download_music(url: str, user_id: int) -> Dict[str, Any]:
    """
    Extract audio and convert to MP3.
    """
    logger.info(f"Music download requested by {user_id}: {url}")

    if not is_ffmpeg_available():
        return {
            "success": False,
            "error": "ffmpeg",
            "filepath": None,
            "filesize": 0,
            "title": None,
        }

    # yt-dlp already extracts to mp3 via postprocessor when media_type=music
    result = await download_media(url, media_type="music", user_id=user_id)

    if result["success"] and result.get("filepath"):
        path = Path(result["filepath"])
        if path.suffix.lower() != ".mp3":
            # Extra conversion if needed
            mp3_path = await convert_to_mp3(path)
            if mp3_path:
                cleanup_file(path)
                result["filepath"] = str(mp3_path)
                result["filesize"] = mp3_path.stat().st_size
                result["ext"] = "mp3"
            else:
                result["success"] = False
                result["error"] = "ffmpeg"
    return result
