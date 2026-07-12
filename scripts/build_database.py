import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV = PROJECT_ROOT / "output" / "all_cutoffs.csv"
DB = PROJECT_ROOT / "database" / "college.db"

df = pd.read_csv(CSV)

conn = sqlite3.connect(DB)

df.to_sql(
    "cutoffs",
    conn,
    if_exists="replace",
    index=True,
    index_label="id"
)

conn.commit()

cursor = conn.cursor()

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_percentile
ON cutoffs(percentile)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_branch
ON cutoffs(branch_name)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_category
ON cutoffs(category)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_college
ON cutoffs(college_name)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_status
ON cutoffs(status)
""")

conn.commit()

print("Database Built Successfully")
print(f"Rows : {len(df)}")

conn.close()