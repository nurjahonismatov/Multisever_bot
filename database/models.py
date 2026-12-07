"""
Database models and schema definitions for MultiSaver Bot.
"""

# Table schemas as SQL strings for aiosqlite

USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    full_name TEXT,
    language TEXT DEFAULT 'en',
    is_active INTEGER DEFAULT 1,
    created_at TEXT DEFAULT (datetime('now')),
    last_activity TEXT DEFAULT (datetime('now'))
);
"""

DOWNLOADS_TABLE = """
CREATE TABLE IF NOT EXISTS downloads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    platform TEXT,
    media_type TEXT,  -- video, music, photo
    url TEXT,
    status TEXT DEFAULT 'pending',  -- pending, success, failed
    file_size INTEGER,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users (user_id)
);
"""

SETTINGS_TABLE = """
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""

STATISTICS_TABLE = """
CREATE TABLE IF NOT EXISTS statistics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    metric TEXT NOT NULL,
    value INTEGER DEFAULT 0,
    updated_at TEXT DEFAULT (datetime('now'))
);
"""

# Indexes
INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_downloads_user_id ON downloads(user_id);",
    "CREATE INDEX IF NOT EXISTS idx_downloads_created_at ON downloads(created_at);",
    "CREATE INDEX IF NOT EXISTS idx_users_language ON users(language);",
]
