"""
Configuration module for MultiSaver Bot.
Loads settings from environment variables.
"""

import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import Field

# Load .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    BOT_TOKEN: str = Field(..., description="Telegram Bot Token from BotFather")
    ADMIN_IDS: str = Field(default="", description="Comma-separated admin Telegram user IDs")
    DATABASE_PATH: str = Field(default="database.db", description="SQLite database path")
    MAX_FILE_SIZE_MB: int = Field(default=49, description="Max file size in MB for Telegram")
    MAX_CONCURRENT_DOWNLOADS: int = Field(default=3, description="Max concurrent downloads")
    DOWNLOAD_PATH: str = Field(default="downloads", description="Path for temporary downloads")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")

    @property
    def admin_ids_list(self) -> List[int]:
        """Parse ADMIN_IDS into list of integers."""
        if not self.ADMIN_IDS.strip():
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip().isdigit()]

    @property
    def max_file_size_bytes(self) -> int:
        """Max file size in bytes."""
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


def get_settings() -> Settings:
    """Get application settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()

# Ensure directories exist
(BASE_DIR / settings.DOWNLOAD_PATH).mkdir(parents=True, exist_ok=True)
(BASE_DIR / "logs").mkdir(parents=True, exist_ok=True)
