"""All the SQLite code for the URL shortener."""

import os
import random
import sqlite3
import string
from datetime import datetime, timezone

DB_PATH = os.path.join("data", "links.db")
CHARACTERS = string.ascii_letters + string.digits
CODE_LENGTH = 6


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # lets us read columns by name
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            url TEXT NOT NULL,
            clicks INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def generate_code():
    return "".join(random.choices(CHARACTERS, k=CODE_LENGTH))


def create_link(url):
    created_at = datetime.now(timezone.utc).isoformat()
    conn = get_connection()

    # Keep generating until we get a code that isn't already used.
    code = generate_code()
    while conn.execute("SELECT 1 FROM links WHERE code = ?", (code,)).fetchone():
        code = generate_code()

    conn.execute(
        "INSERT INTO links (code, url, created_at) VALUES (?, ?, ?)",
        (code, url, created_at),
    )
    conn.commit()
    conn.close()
    return get_link(code)


def get_link(code):
    conn = get_connection()
    row = conn.execute("SELECT * FROM links WHERE code = ?", (code,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_links():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM links ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_click(code):
    conn = get_connection()
    # Adding 1 inside SQL means two clicks at once can't overwrite each other.
    conn.execute("UPDATE links SET clicks = clicks + 1 WHERE code = ?", (code,))
    conn.commit()
    conn.close()
