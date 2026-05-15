import sqlite3
from pathlib import Path

DB_PATH = "numbers.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    """Create the database and table if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS numbers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nine_digit TEXT UNIQUE NOT NULL
        );
    """)

    conn.commit()
    conn.close()