"""
Progress tracking helpers for downloads.
"""

from typing import Callable, Optional
from aiogram.types import Message
from utils.logger import get_logger

logger = get_logger(__name__)


class ProgressTracker:
    """Simple progress tracker that can edit a Telegram message."""

    def __init__(self, message: Message, lang: str = "en"):
        self.message = message
        self.lang = lang
        self.last_percent = -1

    async def update(self, percent: int, status_text: str = "") -> None:
        """Update progress message if percent changed significantly."""
        if abs(percent - self.last_percent) < 5 and percent != 100:
            return
        self.last_percent = percent
        try:
            text = f"{status_text}\n\n⏳ {percent}%"
            await self.message.edit_text(text)
        except Exception as e:
            logger.debug(f"Progress update failed: {e}")
