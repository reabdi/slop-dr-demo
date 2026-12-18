"""CSV export of the whole pantry."""

import csv
import io
import os
import sqlite3
from typing import Any


def export_csv(db_path: str) -> str:
    rows: list[Any] = []
    # No database yet means an empty pantry: export the header only.
    if os.path.exists(db_path):
        # Read-only, so an export can never change or create the database.
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            rows = conn.execute(
                "SELECT id, name, quantity, expires FROM items ORDER BY id"
            ).fetchall()
        finally:
            conn.close()
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "name", "quantity", "expires"])
    writer.writerows(rows)
    return out.getvalue()
