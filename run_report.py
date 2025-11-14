"""
Run the cross-table order detail report on ecommerce.db and print a table.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

DB_PATH = Path("ecommerce.db")
QUERY_PATH = Path("queries.sql")


def load_query() -> str:
    if not QUERY_PATH.exists():
        raise FileNotFoundError("Missing SQL file 'queries.sql'.")
    return QUERY_PATH.read_text().strip()


def main() -> None:
    if not DB_PATH.exists():
        raise FileNotFoundError("Database 'ecommerce.db' not found. Run ingest_sqlite.py first.")

    query = load_query()
    with sqlite3.connect(DB_PATH) as conn:
        df = pd.read_sql_query(query, conn)

    if df.empty:
        print("No records found.")
        return

    print(df.to_string(index=False))
    print(f"\nReturned {len(df)} rows.")


if __name__ == "__main__":
    main()

