"""
Media processing with FFmpeg (audio extraction, conversion).
"""

import asyncio
import shutil
from pathlib import Path
from typing import Optional

from utils.logger import get_logger
from utils.cleanup import cleanup_file

logger = get_logger(__name__)


def is_ffmpeg_available() -> bool:
    """Check if FFmpeg is installed and available in PATH."""
    return shutil.which("ffmpeg") is not None


async def convert_to_mp3(input_path: Path, output_path: Optional[Path] = None, quality: str = "192k") -> Optional[Path]:
    """
    Convert audio/video file to MP3 using FFmpeg.
    Returns path to the MP3 file or None on failure.
    """
    if not is_ffmpeg_available():
        logger.error("FFmpeg is not available")
        return None

    input_path = Path(input_path)
    if not input_path.exists():
        logger.error(f"Input file does not exist: {input_path}")
        return None

    if output_path is None:
        output_path = input_path.with_suffix(".mp3")
    else:
        output_path = Path(output_path)

    cmd = [
        "ffmpeg",
        "-y",
        "-i", str(input_path),
        "-vn",
        "-acodec", "libmp3lame",
        "-b:a", quality,
        "-ar", "44100",
        str(output_path)
    ]

    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        if process.returncode != 0:
            logger.error(f"FFmpeg error: {stderr.decode(errors='ignore')[:500]}")
            return None
        if output_path.exists() and output_path.stat().st_size > 0:
            return output_path
        return None
    except Exception as e:
        logger.exception(f"FFmpeg conversion failed: {e}")
        return None
