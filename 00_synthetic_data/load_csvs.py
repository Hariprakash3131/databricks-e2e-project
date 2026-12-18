"""Loads the 5 CSVs from 00_synthetic_data/data into Azure SQL (database restaurantops).

Run from the project root, with .venv active and SQL_* values in .env:
    python 00_synthetic_data/load_csvs.py

Safe to re-run: it deletes the rows in each table first, then inserts.
"""
import os
import time
from pathlib import Path

import pandas as pd
import pyodbc
from dotenv import load_dotenv

HERE = Path(__file__).parent
DATA_DIR = HERE / "data"

# csv file -> (table, {csv column: table column})
TABLES = {
    "restaurants.csv":       ("dbo.restaurants", {}),
    "customers.csv":         ("dbo.customers", {}),
    "menu_items.csv":        ("dbo.menu_items", {}),
    "historical_orders.csv": ("dbo.historical_orders", {"timestamp": "order_timestamp"}),
    "customer_reviews.csv":  ("dbo.reviews", {}),
}
ROWS_PER_INSERT = 200   # SQL Server allows max 2,100 parameters per statement


def connect() -> pyodbc.Connection:
    load_dotenv(HERE.parent / ".env")
    missing = [k for k in ("SQL_SERVER", "SQL_DATABASE", "SQL_USER", "SQL_PASSWORD") if not os.getenv(k)]
    if missing:
        raise SystemExit(f"Missing in .env: {', '.join(missing)}")

    conn_str = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server=tcp:{os.environ['SQL_SERVER']},1433;"
        f"Database={os.environ['SQL_DATABASE']};"
        f"Uid={os.environ['SQL_USER']};Pwd={os.environ['SQL_PASSWORD']};"
        "Encrypt=yes;TrustServerCertificate=no;Connection Timeout=60;"
    )
    # A paused serverless database wakes up on the first attempt (error 40613), so retry.
    for attempt in range(1, 6):
        try:
            return pyodbc.connect(conn_str)
        except pyodbc.Error as err:
            if err.args[0] == "IM002":
                raise SystemExit("ODBC Driver 18 for SQL Server is not installed. "
                                 "Run: winget install --id Microsoft.msodbcsql.18 -e")
            if attempt == 5:
                raise
            print(f"  connect attempt {attempt} failed ({err.args[0]}); database may be waking up, retrying in 20s...")
            time.sleep(20)


def load_table(cursor: pyodbc.Cursor, csv_name: str, table: str, rename: dict) -> int:
    df = pd.read_csv(DATA_DIR / csv_name, dtype=str, keep_default_na=False).rename(columns=rename)
    columns = list(df.columns)
    rows = [tuple(None if v == "" else v for v in row) for row in df.itertuples(index=False)]

    cursor.execute(f"DELETE FROM {table};")
    col_list = ", ".join(columns)
    one_row = "(" + ", ".join("?" * len(columns)) + ")"
    for start in range(0, len(rows), ROWS_PER_INSERT):
        chunk = rows[start:start + ROWS_PER_INSERT]
        sql = f"INSERT INTO {table} ({col_list}) VALUES " + ", ".join([one_row] * len(chunk))
        cursor.execute(sql, [value for row in chunk for value in row])
    return len(rows)


def main() -> None:
    print("Connecting to Azure SQL...")
    conn = connect()
    cursor = conn.cursor()
    try:
        for csv_name, (table, rename) in TABLES.items():
            count = load_table(cursor, csv_name, table, rename)
            print(f"{table:<22} {count:>6,} rows loaded")
        conn.commit()
        print("\nDone. Now run Part A of sql/03_checks.sql.")
    except Exception:
        conn.rollback()
        print("\nSomething failed, nothing was saved (rolled back).")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()