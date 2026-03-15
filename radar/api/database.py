"""SQLite database setup for Project Radar."""

import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).parent / "radar.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies (
    enterprise_number TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    legal_form TEXT,
    legal_form_code TEXT,
    street TEXT,
    house_number TEXT,
    postal_code TEXT,
    city TEXT,
    region TEXT,
    country_code TEXT DEFAULT 'BE',
    status TEXT DEFAULT 'active',
    start_date TEXT,
    nace_main TEXT,
    nace_main_description TEXT,
    employee_class TEXT,
    phone TEXT,
    email TEXT,
    website TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_companies_name ON companies(name COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_companies_nace ON companies(nace_main);
CREATE INDEX IF NOT EXISTS idx_companies_region ON companies(region);
CREATE INDEX IF NOT EXISTS idx_companies_postal ON companies(postal_code);
CREATE INDEX IF NOT EXISTS idx_companies_status ON companies(status);
CREATE INDEX IF NOT EXISTS idx_companies_legal_form ON companies(legal_form_code);
CREATE INDEX IF NOT EXISTS idx_companies_city ON companies(city);
"""


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.executescript(SCHEMA)
