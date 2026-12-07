"""
Photo download service.
"""

from typing import Dict, Any

from services.downloader import download_photos
from utils.logger import get_logger

logger = get_logger(__name__)


async def download_photos_service(url: str, user_id: int) -> Dict[str, Any]:
    """
    Download photo(s) from supported platforms.
    """
    logger.info(f"Photo download requested by {user_id}: {url}")
    result = await download_photos(url, user_id=user_id)
    return result
