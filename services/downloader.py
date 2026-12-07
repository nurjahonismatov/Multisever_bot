"""
Core download service using yt-dlp.
"""

import asyncio
import json
from pathlib import Path
from typing import Optional, Dict, Any, List, Callable, Awaitable
from concurrent.futures import ThreadPoolExecutor

import yt_dlp

from config import settings, BASE_DIR
from utils.logger import get_logger
from utils.cleanup import get_download_dir, cleanup_file
from utils.validators import sanitize_filename

logger = get_logger(__name__)

# Limit concurrent yt-dlp operations
_executor = ThreadPoolExecutor(max_workers=settings.MAX_CONCURRENT_DOWNLOADS)
_semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_DOWNLOADS)


def _build_ydl_opts(
    output_template: str,
    media_type: str = "video",
    quiet: bool = True,
) -> dict:
    """Build yt-dlp options based on media type."""
    opts = {
        "outtmpl": output_template,
        "quiet": quiet,
        "no_warnings": quiet,
        "noplaylist": True,
        "restrictfilenames": True,
        "windowsfilenames": True,
        "max_filesize": settings.max_file_size_bytes,
        "socket_timeout": 30,
        "retries": 3,
        "fragment_retries": 3,
        "ignoreerrors": False,
        "no_color": True,
        "geo_bypass": True,
    }

    if media_type == "video":
        opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        opts["merge_output_format"] = "mp4"
    elif media_type == "music":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    elif media_type == "photo":
        opts["format"] = "best"
        # For images yt-dlp will download the best available
    return opts


def _download_sync(url: str, opts: dict) -> Dict[str, Any]:
    """Synchronous download using yt-dlp. Runs in thread pool."""
    result = {
        "success": False,
        "filepath": None,
        "title": None,
        "ext": None,
        "filesize": 0,
        "error": None,
        "info": None,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info is None:
                result["error"] = "no_media"
                return result

            # Handle single or playlist-like (but we force noplaylist)
            if "entries" in info and info["entries"]:
                info = info["entries"][0]

            result["info"] = {
                "title": info.get("title") or info.get("id") or "media",
                "ext": info.get("ext"),
                "filesize": info.get("filesize") or info.get("filesize_approx") or 0,
                "duration": info.get("duration"),
                "uploader": info.get("uploader"),
            }
            result["title"] = result["info"]["title"]
            result["ext"] = result["info"]["ext"]
            result["filesize"] = result["info"]["filesize"] or 0

            # Determine final filepath
            prepared = ydl.prepare_filename(info)
            # After postprocessors (e.g. mp3) the extension may change
            if opts.get("postprocessors"):
                prepared = str(Path(prepared).with_suffix(".mp3"))

            path = Path(prepared)
            if path.exists():
                result["filepath"] = str(path)
                result["filesize"] = path.stat().st_size
                result["success"] = True
            else:
                # Try common alternatives
                for alt in [path.with_suffix(".mp4"), path.with_suffix(".mp3"), path.with_suffix(".webm")]:
                    if alt.exists():
                        result["filepath"] = str(alt)
                        result["filesize"] = alt.stat().st_size
                        result["ext"] = alt.suffix.lstrip(".")
                        result["success"] = True
                        break
                if not result["success"]:
                    result["error"] = "file_not_found"
    except yt_dlp.utils.DownloadError as e:
        msg = str(e).lower()
        if "private" in msg or "login" in msg or "unavailable" in msg:
            result["error"] = "private_media"
        elif "supported" in msg or "extractor" in msg:
            result["error"] = "unsupported"
        else:
            result["error"] = "download_failed"
        logger.warning(f"yt-dlp DownloadError: {e}")
    except Exception as e:
        result["error"] = "generic"
        logger.exception(f"Download error: {e}")
    return result


async def download_media(
    url: str,
    media_type: str = "video",
    user_id: int = 0,
) -> Dict[str, Any]:
    """
    Async wrapper for downloading media.
    media_type: video | music | photo
    """
    async with _semaphore:
        download_dir = get_download_dir()
        safe_name = sanitize_filename(f"{user_id}_{media_type}_{int(asyncio.get_event_loop().time())}")
        outtmpl = str(download_dir / f"{safe_name}.%(ext)s")

        opts = _build_ydl_opts(outtmpl, media_type=media_type)

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(_executor, _download_sync, url, opts)
        return result


async def download_photos(url: str, user_id: int = 0) -> Dict[str, Any]:
    """
    Download photo(s). yt-dlp may return a single image or we handle gallery if possible.
    Returns dict with list of filepaths.
    """
    result = await download_media(url, media_type="photo", user_id=user_id)
    if result["success"] and result["filepath"]:
        result["filepaths"] = [result["filepath"]]
    else:
        result["filepaths"] = []
    return result
