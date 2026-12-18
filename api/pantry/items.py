"""Pantry items: validation and storage."""

from datetime import date


class ValidationError(ValueError):
    pass


def validate(payload):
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
        except (TypeError, ValueError):
            raise ValidationError("expires must be a date like 2026-12-31")
    return {"name": name.strip(), "quantity": quantity, "expires": expires}


def list_items(conn):
    rows = conn.execute(
        "SELECT id, name, quantity, expires FROM items"
        " ORDER BY expires IS NULL, expires, name"
    )
    return [dict(row) for row in rows]


def get_item(conn, item_id):
    row = conn.execute(
        "SELECT id, name, quantity, expires FROM items WHERE id = ?", (item_id,)
    ).fetchone()
    return dict(row) if row else None


def add_item(conn, payload):
    item = validate(payload)
    cur = conn.execute(
        "INSERT INTO items (name, quantity, expires) VALUES (?, ?, ?)",
        (item["name"], item["quantity"], item["expires"]),
    )
    conn.commit()
    return {"id": cur.lastrowid, **item}


def delete_item(conn, item_id):
    cur = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    return cur.rowcount > 0
