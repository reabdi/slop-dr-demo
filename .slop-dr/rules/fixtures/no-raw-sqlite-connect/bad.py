import sqlite3


def open_pantry(path: str) -> sqlite3.Connection:
    return sqlite3.connect(path)
