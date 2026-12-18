import sqlite3

from pantry import db


def open_pantry(path: str) -> sqlite3.Connection:
    return db.connect(path)
