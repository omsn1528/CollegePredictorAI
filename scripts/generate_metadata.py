import sqlite3
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "database" / "college.db"
OUTPUT = PROJECT_ROOT / "database" / "college_metadata.csv"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

cursor.execute("""
SELECT DISTINCT
    college_code,
    college_name
FROM cutoffs
ORDER BY college_code
""")

rows = cursor.fetchall()

conn.close()

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    writer.writerow([
        "college_code",
        "college_name",
        "district",
        "college_type",
        "autonomous",
        "minority"
    ])

    for row in rows:
        writer.writerow([
            row["college_code"],
            row["college_name"],
            "",
            "",
            "",
            ""
        ])

print(f"Created metadata for {len(rows)} colleges.")
print(f"Saved to:\n{OUTPUT}")