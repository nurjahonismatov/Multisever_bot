"""
Database connection and initialization for MultiSaver Bot.
"""

import aiosqlite
from pathlib import Path
from typing import Optional

from config import settings, BASE_DIR
from database.models import USERS_TABLE, DOWNLOADS_TABLE, SETTINGS_TABLE, STATISTICS_TABLE, INDEXES
from utils.logger import get_logger

logger = get_logger(__name__)


class Database:
    """Async SQLite database manager."""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = Path(db_path or settings.DATABASE_PATH)
        if not self.db_path.is_absolute():
            self.db_path = BASE_DIR / self.db_path
        self._connection: Optional[aiosqlite.Connection] = None

    async def connect(self) -> None:
        """Establish database connection and create tables."""
        self._connection = await aiosqlite.connect(self.db_path)
        self._connection.row_factory = aiosqlite.Row
        await self._create_tables()
        logger.info(f"Database connected: {self.db_path}")

    async def close(self) -> None:
        """Close database connection."""
        if self._connection:
            await self._connection.close()
            self._connection = None
            logger.info("Database connection closed")

    async def _create_tables(self) -> None:
        """Create all tables and indexes if they do not exist."""
        if not self._connection:
            raise RuntimeError("Database not connected")
        await self._connection.execute(USERS_TABLE)
        await self._connection.execute(DOWNLOADS_TABLE)
        await self._connection.execute(SETTINGS_TABLE)
        await self._connection.execute(STATISTICS_TABLE)
        for index in INDEXES:
            await self._connection.execute(index)
        await self._connection.commit()
        logger.info("Database tables initialized")

    @property
    def conn(self) -> aiosqlite.Connection:
        if not self._connection:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._connection

    async def execute(self, query: str, params: tuple = ()) -> aiosqlite.Cursor:
        """Execute a query and return cursor."""
        cursor = await self.conn.execute(query, params)
        await self.conn.commit()
        return cursor

    async def fetchone(self, query: str, params: tuple = ()) -> Optional[aiosqlite.Row]:
        """Fetch one row."""
        cursor = await self.conn.execute(query, params)
        return await cursor.fetchone()

    async def fetchall(self, query: str, params: tuple = ()) -> list:
        """Fetch all rows."""
        cursor = await self.conn.execute(query, params)
        return await cursor.fetchall()


# Global database instance
db = Database()
