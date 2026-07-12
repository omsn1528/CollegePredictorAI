import sqlite3
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "database" / "college.db"
CSV_PATH = PROJECT_ROOT / "output" / "all_cutoffs.csv"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Clear old data (optional)
cursor.execute("DELETE FROM cutoffs")

count = 0

with open(CSV_PATH, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        cursor.execute("""
            INSERT INTO cutoffs (
                college_code,
                college_name,
                branch_code,
                branch_name,
                seat_type,
                stage,
                category,
                rank,
                percentile
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            row["college_code"],
            row["college_name"],
            row["branch_code"],
            row["branch_name"],
            row["seat_type"],
            row["stage"],
            row["category"],
            int(row["rank"]),
            float(row["percentile"])
        ))

        count += 1

conn.commit()
conn.close()

print(f"Imported {count} records successfully!")
print(DB_PATH)