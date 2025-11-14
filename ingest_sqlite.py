"""
Ingest the synthetic CSV data into an SQLite database.

Steps:
1. Creates (or replaces) the `ecommerce.db` SQLite database.
2. Defines tables matching the CSV schemas.
3. Loads CSVs from ./ecom_data using pandas.
4. Prints row counts for verification.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Dict

import pandas as pd

DATA_DIR = Path("ecom_data")
DB_PATH = Path("ecommerce.db")

TABLE_SCHEMAS: Dict[str, str] = {
    "customers": """
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            signup_date TEXT NOT NULL,
            country TEXT NOT NULL
        )
    """,
    "products": """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
    """,
    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            order_date TEXT NOT NULL,
            total_amount REAL NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """,
    "order_items": """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            item_price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """,
    "payments": """
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            payment_method TEXT NOT NULL,
            payment_date TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(order_id)
        )
    """,
}


def create_tables(connection: sqlite3.Connection) -> None:
    cursor = connection.cursor()
    for schema in TABLE_SCHEMAS.values():
        cursor.execute(schema)
    connection.commit()


def truncate_tables(connection: sqlite3.Connection) -> None:
    cursor = connection.cursor()
    for table in TABLE_SCHEMAS.keys():
        cursor.execute(f"DELETE FROM {table};")
    connection.commit()


def load_csvs(connection: sqlite3.Connection) -> None:
    for table in TABLE_SCHEMAS.keys():
        csv_path = DATA_DIR / f"{table}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"Missing CSV file: {csv_path}")
        df = pd.read_csv(csv_path)
        df.to_sql(table, connection, if_exists="append", index=False)
        print(f"[+] Loaded {len(df)} rows into '{table}'.")


def print_counts(connection: sqlite3.Connection) -> None:
    cursor = connection.cursor()
    print("\nRow counts:")
    for table in TABLE_SCHEMAS.keys():
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        count = cursor.fetchone()[0]
        print(f" - {table}: {count}")


def main() -> None:
    if not DATA_DIR.exists():
        raise FileNotFoundError("Data directory 'ecom_data' not found. Run data_generation.py first.")

    with sqlite3.connect(DB_PATH) as conn:
        create_tables(conn)
        truncate_tables(conn)
        load_csvs(conn)
        print_counts(conn)
    print(f"\nSQLite database ready at {DB_PATH.resolve()}")


if __name__ == "__main__":
    main()

