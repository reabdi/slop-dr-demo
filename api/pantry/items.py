"""Pantry items: validation and storage."""

import sqlite3
from datetime import date
from typing import Any

Item = dict[str, Any]


class ValidationError(ValueError):
    pass


def validate(payload: object) -> Item:
    if not isinstance(payload, dict):
        raise ValidationError("body must be a JSON object")
    name = payload.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("name is required")
    quantity = payload.get("quantity", 1)
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 0:
        raise ValidationError("quantity must be a whole number, 0 or more")
    expires = payload.get("expires")
    if expires is not None:
        try:
            date.fromisoformat(expires)
        except (TypeError, ValueError) as err:
            raise ValidationError("expires must be a date like 2026-12-31") from err
    return {"name": name.strip(), "quantity": quantity, "expires": expires}


def list_items(conn: sqlite3.Connection) -> list[Item]:
    rows = conn.execute(
        "SELECT id, name, quantity, expires FROM items"
        " ORDER BY expires IS NULL, expires, name"
    )
    return [dict(row) for row in rows]


def get_item(conn: sqlite3.Connection, item_id: int) -> Item | None:
    row = conn.execute(
        "SELECT id, name, quantity, expires FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    return dict(row) if row else None


def add_item(conn: sqlite3.Connection, payload: object) -> Item:
    item = validate(payload)
    cur = conn.execute(
        "INSERT INTO items (name, quantity, expires) VALUES (?, ?, ?)",
        (item["name"], item["quantity"], item["expires"]),
    )
    conn.commit()
    return {"id": cur.lastrowid, **item}


def delete_item(conn: sqlite3.Connection, item_id: int) -> bool:
    cur = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    return cur.rowcount > 0
