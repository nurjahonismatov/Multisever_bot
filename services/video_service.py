"""
Video download service.
"""

from typing import Dict, Any

from services.downloader import download_media
from utils.logger import get_logger

logger = get_logger(__name__)


async def download_video(url: str, user_id: int) -> Dict[str, Any]:
    """
    Download a video and return result dict.
    """
    logger.info(f"Video download requested by {user_id}: {url}")
    result = await download_media(url, media_type="video", user_id=user_id)
    return result
