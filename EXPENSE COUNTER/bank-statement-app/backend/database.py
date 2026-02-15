import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "bank_app.db")


def get_db():
    """Get a database connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize database tables."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS statements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            month TEXT NOT NULL,
            year TEXT NOT NULL,
            period_start TEXT,
            period_end TEXT,
            opening_balance REAL DEFAULT 0,
            closing_balance REAL DEFAULT 0,
            upload_date TEXT NOT NULL DEFAULT (datetime('now')),
            total_transactions INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            statement_id INTEGER,
            date TEXT NOT NULL,
            description TEXT,
            withdrawal REAL DEFAULT 0,
            deposit REAL DEFAULT 0,
            balance REAL DEFAULT 0,
            category TEXT DEFAULT 'Other',
            month TEXT NOT NULL,
            year TEXT NOT NULL,
            FOREIGN KEY (statement_id) REFERENCES statements(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS financial_models (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL,
            year TEXT NOT NULL,
            income_statement TEXT NOT NULL DEFAULT '{}',
            balance_sheet TEXT NOT NULL DEFAULT '{}',
            cash_flow TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            UNIQUE(month, year)
        );

        CREATE INDEX IF NOT EXISTS idx_transactions_month_year ON transactions(month, year);
        CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);
        CREATE INDEX IF NOT EXISTS idx_financial_models_month_year ON financial_models(month, year);
    """)

    conn.commit()
    conn.close()


def clear_db():
    """Clear all data from the database by dropping and recreating tables."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Disable foreign key constraints to allow dropping tables in any order
    cursor.execute("PRAGMA foreign_keys=OFF")
    
    # Drop all tables
    cursor.execute("DROP TABLE IF EXISTS transactions")
    cursor.execute("DROP TABLE IF EXISTS statements")
    cursor.execute("DROP TABLE IF EXISTS financial_models")
    
    conn.commit()
    conn.close()
    
    # Re-initialize the database
    init_db()


if __name__ == "__main__":
    init_db()
    print("Database initialized!")
