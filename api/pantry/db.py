"""Database access. Every connection goes through connect()."""

import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    expires TEXT  -- ISO date, or NULL for food that keeps
);
"""


def connect(path: str) -> sqlite3.Connection:
    """Open the database, create the schema if needed, return rows as sqlite3.Row."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn
