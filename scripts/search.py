import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "college.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

percentile = 83.7

cursor.execute("""
SELECT
    college_name,
    branch_name,
    category,
    percentile,
    rank,
    seat_type
FROM cutoffs
WHERE percentile <= ?
ORDER BY percentile DESC
LIMIT 20
""", (percentile,))

rows = cursor.fetchall()

print("=" * 80)
print(f"Top results for {percentile}%")
print("=" * 80)

for row in rows:
    print(
        f"{row['college_name']}\n"
        f"  Branch     : {row['branch_name']}\n"
        f"  Category   : {row['category']}\n"
        f"  Percentile : {row['percentile']}\n"
        f"  Rank       : {row['rank']}\n"
        f"  Seat Type  : {row['seat_type']}\n"
    )

conn.close()