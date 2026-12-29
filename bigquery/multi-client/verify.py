"""Run the portable example in memory. Uses Python 3 and SQLite only."""
import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).resolve().parent
SQL = (HERE / "report.sql").read_text(encoding="utf-8")


def query(statement):
    db = sqlite3.connect(":memory:")
    try:
        result = db.execute(statement)
        return [col[0] for col in result.description], result.fetchall()
    finally:
        db.close()


def check():
    columns, rows = query(SQL)
    with (HERE / "expected.csv").open(newline="", encoding="utf-8") as file:
        expected = list(csv.reader(file))
    actual = [columns] + [
        [client, platform, f"{spend:.2f}", str(count), "" if cpa is None else f"{cpa:.2f}"]
        for client, platform, spend, count, cpa in rows
    ]
    if actual != expected:
        raise SystemExit(f"Report differs from expected.csv: {actual!r}")
    if sum(row[2] for row in rows) != 500:
        raise SystemExit("Expected $500.00 total spend across the four accounts")

    # Deliberately break each input assumption, then check we get no report.
    cases = {
        "unmapped account": ("'303', 'Cedar'", "'404', 'Cedar'"),
        "ambiguous owner": ("'303', 'Cedar'", "'101', 'Cedar'"),
        "duplicate account-day": ("'2026-12-08', '101', 6000", "'2026-12-07', '101', 6000"),
        "missing purchase count": ("'101', 6000, 0", "'101', 6000, NULL"),
    }
    for name, (original, changed) in cases.items():
        if SQL.count(original) != 1 or query(SQL.replace(original, changed))[1]:
            raise SystemExit(f"Check failed for {name}")
    print("PASS: 4 rows, $500.00 total spend, 4 invalid inputs rejected")


if __name__ == "__main__":
    check()
