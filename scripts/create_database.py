import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "database" / "college.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS cutoffs (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    college_code TEXT,
    college_name TEXT,

    branch_code TEXT,
    branch_name TEXT,

    seat_type TEXT,

    stage TEXT,
    category TEXT,

    rank INTEGER,
    percentile REAL

);
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_percentile
ON cutoffs(percentile);
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_college
ON cutoffs(college_name);
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_branch
ON cutoffs(branch_name);
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_category
ON cutoffs(category);
""")

conn.commit()
conn.close()

print("Database created successfully!")
print(DB_PATH)