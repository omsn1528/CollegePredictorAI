"""
scripts/import_enriched_colleges.py
------------------------------------
Reads college_master_list_enriched.csv and updates the colleges table
with district, region, college_type, autonomous, home_university.

Also ensures the colleges table has the `region` column.

Safe to rerun — uses UPDATE (not INSERT) so existing rows are preserved.

Run from project root:
    python scripts/import_enriched_colleges.py
"""

import csv
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH      = PROJECT_ROOT / "database" / "college.db"
CSV_PATH     = PROJECT_ROOT / "college_master_list_enriched.csv"


def main():
    print(f"DB  : {DB_PATH}")
    print(f"CSV : {CSV_PATH}")

    if not CSV_PATH.exists():
        print("ERROR: CSV file not found.")
        return

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # ── 1. Ensure region column exists ────────────────────────────────────────
    c.execute("PRAGMA table_info(colleges)")
    existing_cols = {row[1] for row in c.fetchall()}

    for col, defn in [
        ("region",        "TEXT"),
        ("district",      "TEXT"),
        ("home_university","TEXT"),
    ]:
        if col not in existing_cols:
            c.execute(f"ALTER TABLE colleges ADD COLUMN {col} {defn}")
            print(f"Added column: {col}")

    conn.commit()

    # ── 2. Read CSV ───────────────────────────────────────────────────────────
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"CSV rows: {len(rows)}")

    # ── 3. Update colleges table ──────────────────────────────────────────────
    updated = 0
    skipped = 0

    for row in rows:
        code           = int(row["college_code"])
        district       = row.get("district", "").strip()
        region         = row.get("region", "").strip()
        college_type   = row.get("college_type", "").strip()
        autonomous_raw = row.get("autonomous", "").strip()
        home_univ      = row.get("home_university", "").strip()

        # Normalise autonomous field to match DB format
        autonomous = "Autonomous" if autonomous_raw.lower() == "yes" else "Non-Autonomous"

        # Map college_type from CSV to DB values
        type_map = {
            "Government":             "Government",
            "Government Autonomous":  "Government Autonomous",
            "Government Aided":       "Government Aided",
            "Private":                "Private",
            "Private Autonomous":     "Private Autonomous",
            "University Department":  "University Department",
            "University":             "University",
            "Deemed University":      "Deemed University",
        }
        # If the CSV has a raw type, use it; derive autonomous from it
        if autonomous_raw.lower() == "yes" and college_type == "Private":
            db_type = "Private Autonomous"
        elif autonomous_raw.lower() == "yes" and college_type == "Government":
            db_type = "Government Autonomous"
        else:
            db_type = type_map.get(college_type, college_type)

        # Check the college exists in DB
        c.execute("SELECT college_code FROM colleges WHERE college_code = ?", (code,))
        if not c.fetchone():
            skipped += 1
            continue

        c.execute("""
            UPDATE colleges
            SET district       = ?,
                region         = ?,
                college_type   = ?,
                autonomous     = ?,
                home_university= ?
            WHERE college_code = ?
        """, (district, region, db_type, autonomous, home_univ, code))
        updated += 1

    conn.commit()
    conn.close()

    print(f"Updated : {updated}")
    print(f"Skipped : {skipped} (not in colleges table)")

    # ── 4. Verify ─────────────────────────────────────────────────────────────
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT region, COUNT(*) n FROM colleges
        GROUP BY region ORDER BY n DESC
    """)
    print("\nRegion breakdown:")
    for r in c.fetchall():
        print(f"  {(r[0] or 'NULL'):35s} {r[1]:4d}")

    c.execute("SELECT COUNT(*) FROM colleges WHERE region IS NULL OR region = ''")
    null_count = c.fetchone()[0]
    print(f"\nColleges without region: {null_count}")
    conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()
