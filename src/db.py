"""Database helpers (SQLite — no server needed, the DB is a single file)."""
import sqlite3
from pathlib import Path

from src.config import DB_PATH, FEATURE_COLUMNS

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS input_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    {", ".join(f"{c} REAL NOT NULL" for c in FEATURE_COLUMNS)},
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY,               -- same id as input_data.id
    prediction TEXT NOT NULL,
    prediction_timestamp TEXT NOT NULL,
    FOREIGN KEY (id) REFERENCES input_data (id)
);
"""


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path, timeout=30)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()
