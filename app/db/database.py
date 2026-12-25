import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.config.settings import settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS leave_requests (
    id INTEGER PRIMARY KEY, start TEXT NOT NULL, days INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY, subject TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS meetings (
    id INTEGER PRIMARY KEY, day TEXT NOT NULL, at TEXT NOT NULL, UNIQUE (day, at));
"""


@contextmanager
def connect():
    """Open the database, commit on success, and always close it."""
    path = Path(settings.db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA)
        with connection:
            yield connection
    finally:
        connection.close()
