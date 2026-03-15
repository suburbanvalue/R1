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

-- Phase 2: Financial data from annual accounts
CREATE TABLE IF NOT EXISTS financial_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enterprise_number TEXT NOT NULL REFERENCES companies(enterprise_number),
    fiscal_year INTEGER NOT NULL,
    revenue REAL,
    cost_of_goods_sold REAL,
    gross_profit REAL,
    ebitda REAL,
    ebit REAL,
    net_income REAL,
    total_assets REAL,
    total_equity REAL,
    total_debt REAL,
    cash REAL,
    current_assets REAL,
    current_liabilities REAL,
    employees INTEGER,
    filing_date TEXT,
    source TEXT DEFAULT 'seed',
    UNIQUE(enterprise_number, fiscal_year)
);
CREATE INDEX IF NOT EXISTS idx_fin_enterprise ON financial_data(enterprise_number);
CREATE INDEX IF NOT EXISTS idx_fin_year ON financial_data(fiscal_year);

-- Phase 4: CRM pipeline
CREATE TABLE IF NOT EXISTS pipeline_deals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enterprise_number TEXT NOT NULL REFERENCES companies(enterprise_number),
    stage TEXT NOT NULL DEFAULT 'prospect',
    priority TEXT DEFAULT 'medium',
    assigned_to TEXT,
    deal_value REAL,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now')),
    UNIQUE(enterprise_number)
);
CREATE INDEX IF NOT EXISTS idx_pipeline_stage ON pipeline_deals(stage);

CREATE TABLE IF NOT EXISTS deal_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    deal_id INTEGER NOT NULL REFERENCES pipeline_deals(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    author TEXT DEFAULT 'user',
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_notes_deal ON deal_notes(deal_id);

CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    enterprise_number TEXT NOT NULL REFERENCES companies(enterprise_number),
    name TEXT NOT NULL,
    role TEXT,
    email TEXT,
    phone TEXT,
    notes TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_contacts_enterprise ON contacts(enterprise_number);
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
