"""Counts for a dashboard."""

import sqlite3
from typing import Any


def pantry_stats(db_path: str) -> dict[str, Any]:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, name TEXT NOT NULL,"
            " quantity INTEGER NOT NULL, expires TEXT)"
        )
        total, expired = conn.execute(
            "SELECT COUNT(*), SUM(expires < date('now')) FROM items"
        ).fetchone()
    finally:
        conn.close()
    return {"items": total, "expired": expired or 0}
