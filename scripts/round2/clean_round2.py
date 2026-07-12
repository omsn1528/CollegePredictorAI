"""
scripts/round2/clean_round2.py
--------------------------------
Cleans the raw Round II CSV:
  - Validates percentile (0–100, numeric)
  - Validates rank (positive integer)
  - Validates category (not blank)
  - Forces stage = "II" on every row
  - Removes duplicates (college_code + branch_code + category + seat_type)
  - Writes clean CSV + validation report

Run from project root:
    python scripts/round2/clean_round2.py

Input : imports/round2/raw/round2_raw.csv
Output: imports/round2/cleaned/round2_clean.csv
Log   : imports/round2/logs/clean.log
"""

import csv
import sys
from pathlib import Path

SCRIPTS_DIR  = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

from common.helpers import is_valid_percentile, is_valid_rank

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
RAW_PATH     = PROJECT_ROOT / "imports" / "round2" / "raw"     / "round2_raw.csv"
CLEAN_PATH   = PROJECT_ROOT / "imports" / "round2" / "cleaned" / "round2_clean.csv"
LOG_PATH     = PROJECT_ROOT / "imports" / "round2" / "logs"    / "clean.log"

CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)


REQUIRED_FIELDS = [
    "college_code", "college_name", "branch_code", "branch_name",
    "seat_type", "category", "rank", "percentile",
]

FIELDS_OUT = [
    "college_code", "college_name", "branch_code", "branch_name",
    "seat_type", "stage", "category", "rank", "percentile", "status",
]


def main():
    if not RAW_PATH.exists():
        print(f"ERROR: Raw CSV not found: {RAW_PATH}")
        print("Run extract_round2.py first.")
        sys.exit(1)

    print(f"Input : {RAW_PATH}")
    print(f"Output: {CLEAN_PATH}")
    print()

    with open(RAW_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        raw_rows = list(reader)

    total_raw    = len(raw_rows)
    errors       = []
    clean_rows   = []
    seen         = set()

    for i, row in enumerate(raw_rows, start=1):
        line_errors = []

        # ── Force stage = II ──────────────────────────────────────────────────
        row["stage"] = "II"

        # ── Required fields ───────────────────────────────────────────────────
        for field in REQUIRED_FIELDS:
            if not row.get(field, "").strip():
                line_errors.append(f"Empty field: {field}")

        # ── Percentile ────────────────────────────────────────────────────────
        if not is_valid_percentile(row.get("percentile", "")):
            line_errors.append(f"Invalid percentile: {row.get('percentile')}")

        # ── Rank ──────────────────────────────────────────────────────────────
        if not is_valid_rank(row.get("rank", "")):
            line_errors.append(f"Invalid rank: {row.get('rank')}")

        if line_errors:
            errors.append({"row": i, "errors": line_errors, "data": dict(row)})
            continue

        # ── Deduplicate ───────────────────────────────────────────────────────
        key = (
            row["college_code"].strip(),
            row["branch_code"].strip(),
            row["category"].strip(),
            row["seat_type"].strip(),
        )
        if key in seen:
            continue
        seen.add(key)

        # ── Clean values ──────────────────────────────────────────────────────
        clean_rows.append({
            "college_code": row["college_code"].strip(),
            "college_name": row["college_name"].strip(),
            "branch_code":  row["branch_code"].strip(),
            "branch_name":  row["branch_name"].strip(),
            "seat_type":    row["seat_type"].strip(),
            "stage":        "II",
            "category":     row["category"].strip(),
            "rank":         int(float(row["rank"].strip())),
            "percentile":   float(row["percentile"].strip()),
            "status":       row.get("status", "").strip(),
        })

    # ── Write clean CSV ───────────────────────────────────────────────────────
    with open(CLEAN_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS_OUT)
        writer.writeheader()
        writer.writerows(clean_rows)

    duplicates = total_raw - len(errors) - len(clean_rows)

    # ── Log ───────────────────────────────────────────────────────────────────
    log_lines = [
        "Round II Cleaning Report",
        "========================",
        f"Raw rows       : {total_raw:,}",
        f"Invalid rows   : {len(errors)}",
        f"Duplicates     : {duplicates}",
        f"Clean rows     : {len(clean_rows):,}",
        "",
    ]

    if errors:
        log_lines.append("Errors (first 20):")
        for e in errors[:20]:
            log_lines.append(f"  Row {e['row']}: {', '.join(e['errors'])}")
            log_lines.append(f"    {e['data']}")

    log_text = "\n".join(log_lines)
    LOG_PATH.write_text(log_text, encoding="utf-8")

    print(log_text)
    print(f"\nLog saved: {LOG_PATH}")
    print()

    if len(clean_rows) == 0:
        print("ERROR: No clean rows produced. Check the log.")
        sys.exit(1)

    print("Review the cleaned CSV, then run:")
    print("  python scripts/round2/import_round2.py")


if __name__ == "__main__":
    main()
