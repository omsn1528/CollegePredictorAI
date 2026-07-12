"""
scripts/round2/extract_round2.py
---------------------------------
Extracts raw cutoff data from CAP Round II PDF.

Layout is identical to Round I (same parsers reused).
The only difference: output goes to imports/round2/raw/round2_raw.csv

Run from project root:
    python scripts/round2/extract_round2.py

Output:
    imports/round2/raw/round2_raw.csv
"""

import sys
import time
from pathlib import Path

# ── Make Round I parsers importable ───────────────────────────────────────────
SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))

import pdfplumber
import csv

from page_parser import parse_page   # reuse Round I parser — layout is identical

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
PDF_PATH     = PROJECT_ROOT / "pdf" / "cutoff2025Round2.pdf"
OUTPUT_PATH  = PROJECT_ROOT / "imports" / "round2" / "raw" / "round2_raw.csv"
LOG_PATH     = PROJECT_ROOT / "imports" / "round2" / "logs" / "extract.log"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


FIELDS = [
    "college_code", "college_name", "branch_code", "branch_name",
    "seat_type", "stage", "category", "rank", "percentile", "status",
]


def main():
    if not PDF_PATH.exists():
        print(f"ERROR: PDF not found at {PDF_PATH}")
        sys.exit(1)

    print(f"PDF    : {PDF_PATH}")
    print(f"Output : {OUTPUT_PATH}")
    print()

    start = time.time()
    all_records: list[dict] = []
    pages_with_data = 0
    pages_empty     = 0

    with pdfplumber.open(PDF_PATH) as pdf:
        total_pages = len(pdf.pages)
        print(f"Total pages: {total_pages}")
        print()

        for page_num in range(total_pages):
            text = pdf.pages[page_num].extract_text() or ""
            records = parse_page(text)

            if records:
                all_records.extend(records)
                pages_with_data += 1
            else:
                pages_empty += 1

            if (page_num + 1) % 100 == 0 or page_num + 1 == total_pages:
                print(f"  Page {page_num + 1:5d}/{total_pages}  |  "
                      f"records so far: {len(all_records):,}")

    elapsed = time.time() - start

    # ── Write raw CSV ──────────────────────────────────────────────────────────
    if not all_records:
        print("\nERROR: No records extracted.")
        sys.exit(1)

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(all_records)

    # ── Log ───────────────────────────────────────────────────────────────────
    log = (
        f"Round II Extraction Log\n"
        f"=======================\n"
        f"PDF            : {PDF_PATH.name}\n"
        f"Total pages    : {total_pages}\n"
        f"Pages w/ data  : {pages_with_data}\n"
        f"Pages empty    : {pages_empty}\n"
        f"Records extracted: {len(all_records):,}\n"
        f"Time taken     : {elapsed:.1f}s\n"
        f"Output         : {OUTPUT_PATH}\n"
    )
    LOG_PATH.write_text(log, encoding="utf-8")

    print()
    print(log)
    print("Next step:")
    print("  python scripts/round2/clean_round2.py")


if __name__ == "__main__":
    main()
