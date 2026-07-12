"""
create_college_master.py
------------------------
Creates and populates the `college_master` table in college.db.

This table holds one row per college (keyed by college_code), with metadata
derived from the existing `cutoffs` table. No external data source required.

Fields derived from `status`:
  college_type   – e.g. Government, Private, University Department
  home_university– text after " : " in status
  autonomous     – True if "Autonomous" appears in status
  minority       – True if "Minority" appears in status

Fields that need external data (NULL for now, fillable later):
  district
  city
  website

Run from project root:
  python scripts/create_college_master.py
"""

import sqlite3
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "college.db"

# ── Status parsing (mirrors api/main.py) ───────────────────────────────────────

_COLLEGE_TYPE_RULES: list[tuple[str, str]] = [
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


def _normalize_college_type(status: str) -> str:
    s = status.strip()
    for prefix, label in _COLLEGE_TYPE_RULES:
        if s.startswith(prefix):
            return label
    return "Other"


def _parse_home_university(status: str) -> str | None:
    if " : " not in status:
        return None
    university = status.split(" : ", 1)[-1].strip()
    return university or None


def _is_autonomous(status: str) -> bool:
    return "Autonomous" in status


def _is_minority(status: str) -> bool:
    return "Minority" in status


# ── Main ───────────────────────────────────────────────────────────────────────

def create_college_master():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # ── 1. Drop and recreate the table ─────────────────────────────────────────

    c.execute("DROP TABLE IF EXISTS college_master")
    c.execute("""
        CREATE TABLE college_master (
            college_code    INTEGER PRIMARY KEY,
            college_name    TEXT    NOT NULL,
            status          TEXT,
            college_type    TEXT,
            home_university TEXT,
            autonomous      INTEGER DEFAULT 0,   -- 0/1 boolean
            minority        INTEGER DEFAULT 0,   -- 0/1 boolean
            district        TEXT,                -- NULL: no source data yet
            city            TEXT,                -- NULL: no source data yet
            website         TEXT                 -- NULL: no source data yet
        )
    """)

    # ── 2. Extract distinct colleges from cutoffs ───────────────────────────────

    c.execute("""
        SELECT
            college_code,
            college_name,
            status,
            COUNT(*) AS row_count
        FROM cutoffs
        GROUP BY college_code
        ORDER BY college_code
    """)
    rows = c.fetchall()
    print(f"Found {len(rows)} distinct colleges in cutoffs table.")

    # ── 3. Insert into college_master ──────────────────────────────────────────

    inserted = 0
    for row in rows:
        code   = row["college_code"]
        name   = row["college_name"]
        status = row["status"] or ""

        c.execute("""
            INSERT INTO college_master
                (college_code, college_name, status,
                 college_type, home_university, autonomous, minority)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            code,
            name,
            status,
            _normalize_college_type(status),
            _parse_home_university(status),
            int(_is_autonomous(status)),
            int(_is_minority(status)),
        ))
        inserted += 1

    conn.commit()
    conn.close()

    print(f"Inserted {inserted} rows into college_master.")
    print(f"Database: {DB_PATH}")
    print()
    print("college_master table is ready.")
    print("Fields: college_code, college_name, status, college_type,")
    print("        home_university, autonomous, minority,")
    print("        district (NULL), city (NULL), website (NULL)")
    print()
    print("To add district data later:")
    print("  UPDATE college_master SET district = 'Pune' WHERE college_code = 6006;")
    print("  or import a CSV mapping college_code -> district.")


if __name__ == "__main__":
    create_college_master()
