"""
scripts/round2/import_round2.py
---------------------------------
Imports the cleaned Round II CSV into the production college.db.

Safety rules:
  1. Creates a timestamped backup BEFORE touching the DB.
  2. DELETE FROM cutoffs WHERE stage='II'  (Round I rows untouched)
  3. INSERT clean Round II rows (stage = 'II' enforced).
  4. Validate each row before insert — skip invalids.
  5. Print a full log at the end.

Run from project root:
    python scripts/round2/import_round2.py

Input : imports/round2/cleaned/round2_clean.csv
DB    : database/college.db
"""

import csv
import sys
import time
import shutil
from datetime import datetime
from pathlib import Path

SCRIPTS_DIR  = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import sqlite3
from common.helpers import is_valid_percentile, is_valid_rank, college_exists

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CLEAN_PATH   = PROJECT_ROOT / "imports" / "round2" / "cleaned" / "round2_clean.csv"
DB_PATH      = PROJECT_ROOT / "database" / "college.db"
BACKUP_DIR   = PROJECT_ROOT / "database"
LOG_PATH     = PROJECT_ROOT / "imports" / "round2" / "logs" / "import.log"


# ── New Round II Colleges Mapping ─────────────────────────────────────────────
# These 4 colleges only appear in Round II and must be added on-the-fly to colleges table.
NEW_COLLEGES = {
    2758: {
        "district": "Aurangabad",
        "region": "CS Sambhajinagar Region"
    },
    4703: {
        "district": "Chandrapur",
        "region": "Nagpur Region"
    },
    5545: {
        "district": "Dhule",
        "region": "Nashik Region"
    },
    6625: {
        "district": "Pune",
        "region": "Pune Region"
    }
}


def backup_db() -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = BACKUP_DIR / f"college_r2_backup_{ts}.db"
    shutil.copy2(DB_PATH, backup_path)
    return backup_path


def main():
    if not CLEAN_PATH.exists():
        print(f"ERROR: Clean CSV not found: {CLEAN_PATH}")
        print("Run clean_round2.py first.")
        sys.exit(1)

    print(f"Input : {CLEAN_PATH}")
    print(f"DB    : {DB_PATH}")
    print()

    # ── 1. Read clean CSV ─────────────────────────────────────────────────────
    with open(CLEAN_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    print(f"Rows in clean CSV : {len(rows):,}")

    # ── 2. Backup ─────────────────────────────────────────────────────────────
    backup_path = backup_db()
    print(f"Backup created    : {backup_path.name}")
    print()

    # ── 3. Connect ────────────────────────────────────────────────────────────
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # ── 4. Delete existing Round II ───────────────────────────────────────────
    c.execute("SELECT COUNT(*) FROM cutoffs WHERE stage='II'")
    old_count = c.fetchone()[0]
    c.execute("DELETE FROM cutoffs WHERE stage='II'")
    conn.commit()
    print(f"Deleted old Round II rows : {old_count}")

    # ── 5. Insert with validation ─────────────────────────────────────────────
    start      = time.time()
    inserted   = 0
    skipped    = 0
    skip_log   = []

    for i, row in enumerate(rows, start=1):
        skip_reasons = []

        # Enforce stage = II
        if str(row.get("stage", "")).upper() != "II":
            skip_reasons.append("stage != II")

        if not is_valid_percentile(str(row.get("percentile", ""))):
            skip_reasons.append(f"bad percentile: {row.get('percentile')}")

        if not is_valid_rank(str(row.get("rank", ""))):
            skip_reasons.append(f"bad rank: {row.get('rank')}")

        if not row.get("category", "").strip():
            skip_reasons.append("empty category")

        if not row.get("branch_code", "").strip():
            skip_reasons.append("empty branch_code")

        # College must exist in colleges table (or be dynamically added)
        try:
            code = int(row["college_code"])
        except (ValueError, KeyError):
            skip_reasons.append(f"invalid college_code: {row.get('college_code')}")
            code = None

        if code and not college_exists(conn, code):
            if code in NEW_COLLEGES:
                meta = NEW_COLLEGES[code]
                raw_status = row.get("status", "").strip()
                
                # Derive attributes
                ctype = "Other"
                for prefix, label in [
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
                ]:
                    if raw_status.startswith(prefix):
                        ctype = label
                        break
                
                h_univ = None
                if " : " in raw_status:
                    h_univ = raw_status.split(" : ", 1)[-1].strip() or None
                
                auton = "Autonomous" if "Autonomous" in raw_status else "Non-Autonomous"
                minor = "Yes" if "Minority" in raw_status else "No"
                
                c.execute("""
                    INSERT INTO colleges (
                        college_code, college_name, district, city, 
                        home_university, college_type, autonomous, 
                        minority, status, website, region
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    code,
                    row["college_name"].strip(),
                    meta["district"],
                    meta["district"],
                    h_univ,
                    ctype,
                    auton,
                    minor,
                    raw_status,
                    None,
                    meta["region"]
                ))
                # Commit to make it available for subsequent rows of this college
                conn.commit()
                print(f"  Dynamically added new college to colleges table: {code} - {row['college_name']}")
            else:
                skip_reasons.append(f"college_code {code} not in colleges table")

        if skip_reasons:
            skipped += 1
            skip_log.append({"row": i, "reasons": skip_reasons})
            continue

        c.execute("""
            INSERT INTO cutoffs
                (college_code, college_name, branch_code, branch_name,
                 seat_type, stage, category, rank, percentile, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            int(row["college_code"]),
            row["college_name"].strip(),
            row["branch_code"].strip(),
            row["branch_name"].strip(),
            row["seat_type"].strip(),
            "II",
            row["category"].strip(),
            int(float(row["rank"])),
            float(row["percentile"]),
            row.get("status", "").strip(),
        ))
        inserted += 1

        if inserted % 5000 == 0:
            conn.commit()
            print(f"  Inserted {inserted:,} rows…")

    conn.commit()
    conn.close()

    elapsed = time.time() - start

    # ── 6. Verify ─────────────────────────────────────────────────────────────
    conn2 = sqlite3.connect(DB_PATH)
    c2 = conn2.cursor()
    c2.execute("SELECT COUNT(*) FROM cutoffs WHERE stage='I'")
    r1_count = c2.fetchone()[0]
    c2.execute("SELECT COUNT(*) FROM cutoffs WHERE stage='II'")
    r2_count = c2.fetchone()[0]
    conn2.close()

    # ── 7. Log ────────────────────────────────────────────────────────────────
    log_lines = [
        "Round II Import Log",
        "===================",
        f"Timestamp      : {datetime.now().isoformat()}",
        f"CSV rows       : {len(rows):,}",
        f"Inserted       : {inserted:,}",
        f"Skipped        : {skipped}",
        f"Time taken     : {elapsed:.1f}s",
        f"Backup         : {backup_path.name}",
        "",
        "DB state after import:",
        f"  Round I rows : {r1_count:,}",
        f"  Round II rows: {r2_count:,}",
        f"  Total        : {r1_count + r2_count:,}",
        "",
    ]

    if skip_log:
        log_lines.append("Skipped rows (first 20):")
        for s in skip_log[:20]:
            log_lines.append(f"  Row {s['row']}: {', '.join(s['reasons'])}")

    log_text = "\n".join(log_lines)
    LOG_PATH.write_text(log_text, encoding="utf-8")

    print()
    print(log_text)
    print(f"Log: {LOG_PATH}")


if __name__ == "__main__":
    main()
