"""
Database query helpers for MultiSaver Bot.
"""

from typing import Optional, List, Dict, Any
from datetime import datetime

from database.database import db
from utils.logger import get_logger

logger = get_logger(__name__)


# -------------------- Users --------------------

async def get_or_create_user(user_id: int, username: Optional[str] = None, full_name: Optional[str] = None) -> dict:
    """Get existing user or create a new one."""
    row = await db.fetchone("SELECT * FROM users WHERE user_id = ?", (user_id,))
    if row:
        await db.execute(
            "UPDATE users SET last_activity = ?, username = COALESCE(?, username), full_name = COALESCE(?, full_name) WHERE user_id = ?",
            (datetime.utcnow().isoformat(), username, full_name, user_id)
        )
        return dict(row)
    await db.execute(
        "INSERT INTO users (user_id, username, full_name, language) VALUES (?, ?, ?, ?)",
        (user_id, username, full_name, "en")
    )
    row = await db.fetchone("SELECT * FROM users WHERE user_id = ?", (user_id,))
    return dict(row) if row else {}


async def get_user_language(user_id: int) -> str:
    """Get user's preferred language."""
    row = await db.fetchone("SELECT language FROM users WHERE user_id = ?", (user_id,))
    return row["language"] if row else "en"


async def set_user_language(user_id: int, language: str) -> None:
    """Set user's preferred language."""
    await db.execute(
        "UPDATE users SET language = ?, last_activity = ? WHERE user_id = ?",
        (language, datetime.utcnow().isoformat(), user_id)
    )


async def get_total_users() -> int:
    """Get total number of users."""
    row = await db.fetchone("SELECT COUNT(*) as count FROM users")
    return row["count"] if row else 0


async def get_active_users(days: int = 7) -> int:
    """Get users active in the last N days."""
    row = await db.fetchone(
        "SELECT COUNT(*) as count FROM users WHERE last_activity >= datetime('now', ?)",
        (f"-{days} days",)
    )
    return row["count"] if row else 0


# -------------------- Downloads --------------------

async def add_download(
    user_id: int,
    platform: str,
    media_type: str,
    url: str,
    status: str = "pending",
    file_size: int = 0
) -> int:
    """Add a download record and return its ID."""
    cursor = await db.execute(
        "INSERT INTO downloads (user_id, platform, media_type, url, status, file_size) VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, platform, media_type, url, status, file_size)
    )
    return cursor.lastrowid


async def update_download_status(download_id: int, status: str, file_size: int = 0) -> None:
    """Update download status and optional file size."""
    await db.execute(
        "UPDATE downloads SET status = ?, file_size = ? WHERE id = ?",
        (status, file_size, download_id)
    )


async def get_user_downloads(user_id: int, limit: int = 10) -> List[dict]:
    """Get recent downloads for a user."""
    rows = await db.fetchall(
        "SELECT * FROM downloads WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit)
    )
    return [dict(r) for r in rows]


async def get_download_stats() -> Dict[str, Any]:
    """Get overall download statistics."""
    total = await db.fetchone("SELECT COUNT(*) as count FROM downloads")
    success = await db.fetchone("SELECT COUNT(*) as count FROM downloads WHERE status = 'success'")
    video = await db.fetchone("SELECT COUNT(*) as count FROM downloads WHERE media_type = 'video' AND status = 'success'")
    music = await db.fetchone("SELECT COUNT(*) as count FROM downloads WHERE media_type = 'music' AND status = 'success'")
    photo = await db.fetchone("SELECT COUNT(*) as count FROM downloads WHERE media_type = 'photo' AND status = 'success'")

    platforms = await db.fetchall(
        "SELECT platform, COUNT(*) as count FROM downloads WHERE status = 'success' GROUP BY platform"
    )

    return {
        "total": total["count"] if total else 0,
        "success": success["count"] if success else 0,
        "video": video["count"] if video else 0,
        "music": music["count"] if music else 0,
        "photo": photo["count"] if photo else 0,
        "platforms": {r["platform"]: r["count"] for r in platforms}
    }


async def get_recent_activity(limit: int = 20) -> List[dict]:
    """Get recent download activity."""
    rows = await db.fetchall(
        """
        SELECT d.*, u.username, u.full_name 
        FROM downloads d 
        LEFT JOIN users u ON d.user_id = u.user_id 
        ORDER BY d.created_at DESC 
        LIMIT ?
        """,
        (limit,)
    )
    return [dict(r) for r in rows]
