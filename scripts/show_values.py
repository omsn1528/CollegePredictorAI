import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB = PROJECT_ROOT / "database" / "college.db"

conn = sqlite3.connect(DB)
cursor = conn.cursor()

columns = [
    "category",
    "seat_type",
    "branch_name",
    "status"
]

for col in columns:

    print("\n========================")
    print(col.upper())
    print("========================")

    cursor.execute(f"""
        SELECT DISTINCT {col}
        FROM cutoffs
        ORDER BY {col}
    """)

    rows = cursor.fetchall()

    for r in rows:
        print(r[0])

conn.close()