"""
URL and input validation utilities.
"""

import re
from urllib.parse import urlparse
from typing import Optional, Tuple

# Supported platform patterns
PLATFORM_PATTERNS = {
    "instagram": [
        r"(?:https?://)?(?:www\.)?instagram\.com/(?:p|reel|tv|stories)/[\w\-]+/?",
        r"(?:https?://)?(?:www\.)?instagr\.am/(?:p|reel)/[\w\-]+/?",
    ],
    "tiktok": [
        r"(?:https?://)?(?:www\.)?(?:vm\.)?tiktok\.com/@[\w\.-]+/video/\d+",
        r"(?:https?://)?(?:www\.)?tiktok\.com/t/[\w]+/?",
        r"(?:https?://)?(?:vt\.)?tiktok\.com/[\w]+/?",
    ],
    "pinterest": [
        r"(?:https?://)?(?:www\.)?pinterest\.(?:com|co\.\w{2}|ru)/pin/\d+/?",
        r"(?:https?://)?(?:www\.)?pin\.it/[\w]+/?",
    ],
    "snapchat": [
        r"(?:https?://)?(?:www\.)?snapchat\.com/(?:add|t)/[\w\.\-]+/?",
        r"(?:https?://)?(?:www\.)?story\.snapchat\.com/s/[\w\.\-]+/?",
    ],
}


def is_valid_url(url: str) -> bool:
    """Basic URL validation."""
    try:
        result = urlparse(url.strip())
        return all([result.scheme in ("http", "https"), result.netloc])
    except Exception:
        return False


def detect_platform(url: str) -> Optional[str]:
    """Detect platform from URL. Returns platform name or None."""
    url = url.strip()
    for platform, patterns in PLATFORM_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return platform
    # Fallback for yt-dlp supported domains
    domain = urlparse(url).netloc.lower()
    if "instagram" in domain or "instagr.am" in domain:
        return "instagram"
    if "tiktok" in domain:
        return "tiktok"
    if "pinterest" in domain or "pin.it" in domain:
        return "pinterest"
    if "snapchat" in domain:
        return "snapchat"
    return None


def validate_media_url(url: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Validate URL and detect platform.
    Returns: (is_valid, platform, error_message_key)
    """
    if not url or not isinstance(url, str):
        return False, None, "error_invalid_url"

    url = url.strip()
    if not is_valid_url(url):
        return False, None, "error_invalid_url"

    platform = detect_platform(url)
    if not platform:
        return False, None, "error_unsupported_platform"

    return True, platform, None


def sanitize_filename(name: str, max_length: int = 100) -> str:
    """Sanitize a string for use as filename."""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", "_", name)
    return name[:max_length].strip("._")
