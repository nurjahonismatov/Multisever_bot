"""
Temporary file cleanup utilities.
"""

import os
import shutil
from pathlib import Path
from typing import Union

from config import settings, BASE_DIR
from utils.logger import get_logger

logger = get_logger(__name__)


def cleanup_file(path: Union[str, Path]) -> None:
    """Safely remove a single file."""
    try:
        p = Path(path)
        if p.exists() and p.is_file():
            p.unlink()
            logger.debug(f"Cleaned up file: {p}")
    except Exception as e:
        logger.warning(f"Failed to cleanup file {path}: {e}")


def cleanup_directory(path: Union[str, Path], keep_gitkeep: bool = True) -> None:
    """Remove all files in a directory (optionally keep .gitkeep)."""
    try:
        p = Path(path)
        if not p.exists() or not p.is_dir():
            return
        for item in p.iterdir():
            if keep_gitkeep and item.name == ".gitkeep":
                continue
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
        logger.debug(f"Cleaned up directory: {p}")
    except Exception as e:
        logger.warning(f"Failed to cleanup directory {path}: {e}")


def get_download_dir() -> Path:
    """Return the download directory path, creating it if needed."""
    d = BASE_DIR / settings.DOWNLOAD_PATH
    d.mkdir(parents=True, exist_ok=True)
    return d


def cleanup_old_downloads(max_age_hours: int = 2) -> None:
    """Remove files older than max_age_hours from download directory."""
    import time
    try:
        d = get_download_dir()
        now = time.time()
        max_age = max_age_hours * 3600
        for item in d.iterdir():
            if item.name == ".gitkeep":
                continue
            if item.is_file() and (now - item.stat().st_mtime) > max_age:
                item.unlink()
                logger.debug(f"Removed old file: {item}")
    except Exception as e:
        logger.warning(f"Old downloads cleanup failed: {e}")
