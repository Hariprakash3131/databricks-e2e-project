"""Runs a .sql file against Azure SQL (database in .env) and prints any results.

Use this instead of the VS Code SQL extension:
    python 00_synthetic_data/run_sql.py 00_synthetic_data/sql/01_create_tables.sql
    python 00_synthetic_data/run_sql.py 00_synthetic_data/sql/03_checks.sql --part A

The file is split into batches on lines that contain only GO (like SSMS does).
"""
import argparse
import re
import sys
from pathlib import Path

import pyodbc

from load_csvs import connect   # same .env settings and retry logic


def split_batches(sql_text: str) -> list[str]:
    batches = re.split(r"^\s*GO\s*;?\s*$", sql_text, flags=re.IGNORECASE | re.MULTILINE)
    return [b.strip() for b in batches if b.strip()]


def pick_part(sql_text: str, part: str) -> str:
    """Keep only '===== Part A' or '===== Part B' section of 03_checks.sql."""
    sections = re.split(r"^-- =+ Part ([A-Z])[^\n]*", sql_text, flags=re.MULTILINE)
    for i in range(1, len(sections), 2):
        if sections[i].upper() == part.upper():
            return sections[i + 1]
    raise SystemExit(f"No '===== Part {part}' section found in the file.")


def print_results(cursor: pyodbc.Cursor) -> None:
    while True:
        # PRINT output: the Lakeflow procedures report warnings this way
        for _, message in cursor.messages or []:
            print(message.split("[SQL Server]")[-1])
        if cursor.description:
            headers = [col[0] or "(no name)" for col in cursor.description]
            rows = cursor.fetchall()
            print(" | ".join(headers))
            print("-" * max(20, len(" | ".join(headers))))
            for row in rows:
                print(" | ".join("NULL" if v is None else str(v) for v in row))
            print()
        if not cursor.nextset():
            break


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("sql_file")
    parser.add_argument("--part", help="only run this Part (A or B) of a checks file")
    args = parser.parse_args()
    sys.stdout.reconfigure(errors="replace")   # some consoles cannot print symbols like ✓

    text = Path(args.sql_file).read_text(encoding="utf-8-sig")
    if args.part:
        text = pick_part(text, args.part)
    batches = split_batches(text)

    print(f"Connecting to Azure SQL... ({len(batches)} batch(es) in {args.sql_file})")
    conn = connect()
    conn.autocommit = True
    cursor = conn.cursor()
    for n, batch in enumerate(batches, 1):
        try:
            cursor.execute(batch)
            print_results(cursor)
        except pyodbc.Error as err:
            print(f"\nBatch {n} failed:\n{err}\n--- batch starts with ---\n{batch[:300]}")
            sys.exit(1)
    print("Finished: all batches ran successfully.")
    conn.close()


if __name__ == "__main__":
    main()