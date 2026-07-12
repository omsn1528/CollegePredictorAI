"""
scripts/migrate_colleges.py
---------------------------
Creates (or recreates) the `colleges` table in college.db.

One row per college. All fields that can be derived from the existing
`status` column are populated automatically. Fields with no source data
(district, city, website) are left NULL — ready for future enrichment.

Safe to rerun: drops and recreates the table each time.

Run from the project root:
    python scripts/migrate_colleges.py
"""

import sqlite3
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "college.db"

# ── Status parsers (mirror api/main.py for consistency) ───────────────────────

_TYPE_RULES: list[tuple[str, str]] = [
    ("Deemed University",               "Deemed University"),
    ("Government-Aided Autonomous",     "Government Aided Autonomous"),
    ("Government Aided Autonomous",     "Government Aided Autonomous"),
    ("Government Autonomous",           "Government Autonomous"),
    ("Government-Aided",                "Government Aided"),
    ("Government Aided",                "Government Aided"),
    ("Government",                      "Government"),
    ("Un-Aided Autonomous",             "Private Autonomous"),
    ("Un-Aided",                        "Private"),
    ("University Managed Autonomous",   "University Managed Autonomous"),
    ("University Managed",              "University Managed"),
    ("University Autonomous",           "University Autonomous"),
    ("University Department",           "University Department"),
    ("University",                      "University"),
]


def _college_type(status: str) -> str:
    s = status.strip()
    for prefix, label in _TYPE_RULES:
        if s.startswith(prefix):
            return label
    return "Other"


def _home_university(status: str) -> str | None:
    if " : " not in status:
        return None
    return status.split(" : ", 1)[-1].strip() or None


def _autonomous(status: str) -> str:
    return "Autonomous" if "Autonomous" in status else "Non-Autonomous"


def _minority(status: str) -> str:
    return "Yes" if "Minority" in status else "No"


# ── Main ───────────────────────────────────────────────────────────────────────

def migrate():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    print(f"Database: {DB_PATH}")

    # ── 1. Create colleges table (drop old if exists) ──────────────────────────
    c.execute("DROP TABLE IF EXISTS colleges")
    c.execute("DROP TABLE IF EXISTS college_master")   # remove old name too

    c.execute("""
        CREATE TABLE colleges (
            college_code     INTEGER PRIMARY KEY,
            college_name     TEXT    NOT NULL,
            district         TEXT,               -- NULL: no source data yet
            city             TEXT,               -- NULL: no source data yet
            home_university  TEXT,               -- derived from status
            college_type     TEXT,               -- derived from status
            autonomous       TEXT,               -- 'Autonomous' / 'Non-Autonomous'
            minority         TEXT,               -- 'Yes' / 'No'
            status           TEXT,               -- raw status from cutoffs
            website          TEXT                -- NULL: no source data yet
        )
    """)
    print("Created 'colleges' table.")

    # ── 2. Extract one row per college from cutoffs ────────────────────────────
    c.execute("""
        SELECT college_code, college_name, status
        FROM cutoffs
        GROUP BY college_code
        ORDER BY college_code
    """)
    rows = c.fetchall()
    print(f"Found {len(rows)} distinct colleges.")

    # ── 3. Insert into colleges ────────────────────────────────────────────────
    inserted = 0
    for row in rows:
        code   = row["college_code"]
        name   = row["college_name"]
        status = row["status"] or ""

        c.execute("""
            INSERT INTO colleges
                (college_code, college_name, home_university,
                 college_type, autonomous, minority, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            code,
            name,
            _home_university(status),
            _college_type(status),
            _autonomous(status),
            _minority(status),
            status,
        ))
        inserted += 1

    conn.commit()

    # ── 4. Summary ─────────────────────────────────────────────────────────────
    c.execute("""
        SELECT college_type, COUNT(*) n
        FROM colleges GROUP BY college_type ORDER BY n DESC
    """)
    print(f"\nInserted {inserted} colleges.")
    print("\nBreakdown by college_type:")
    for r in c.fetchall():
        print(f"  {r[0]:35s} {r[1]:4d} colleges")

    c.execute("""
        SELECT autonomous, COUNT(*) n
        FROM colleges GROUP BY autonomous
    """)
    print("\nAutonomous status:")
    for r in c.fetchall():
        print(f"  {r[0]}: {r[1]}")

    conn.close()
    print("\n✓ Migration complete.")
    print("  Fields with no source (district, city, website) are NULL.")
    print("  Add district data via:")
    print("    UPDATE colleges SET district='Pune' WHERE college_code=6006;")


if __name__ == "__main__":
    migrate()
