"""
db.py
Small helper module for opening/closing the SQLite connection.
Kept separate from app.py so both submit_obituary.py and view_obituaries.py
can import it without circular imports.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "obituary_platform.db")


def get_db_connection():
    """
    Opens a connection to obituary_platform.db and sets row_factory
    so query results come back as dict-like Row objects instead of
    plain tuples (much easier to use in templates: row['name']).
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """
    Creates the obituaries table if it doesn't already exist.
    Called once when the app starts up.
    """
    schema_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.sql")
    conn = get_db_connection()
    with open(schema_path, "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
