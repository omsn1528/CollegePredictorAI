"""
Export CAP Round I cutoff data for DEF-SEBC categories with GOPEN companion rows.

Categories targeted:
  DEF:   DEFRSEBC, DEFSEBCS  (the two SEBC-related DEF categories in Round I)
  GOPEN: GOPENH, GOPENO, GOPENS  (all 3 GOPEN variants)

Rule:
  - Include all DEFRSEBC / DEFSEBCS rows
  - For each (college_code, branch_name) that has ANY DEF row,
    ALSO include the GOPENH / GOPENO / GOPENS rows for same pair
  - Pure-GOPEN rows (no DEF present for that college+branch) are EXCLUDED
  - Sorted: rank ASC (rank 1 = best = most competitive, shown first)

Output:
  exports/cap_r1_def_sebc_with_gopen.csv
  exports/cap_r1_def_sebc_with_gopen.xlsx
"""

import sqlite3
import csv
import os
import sys

DB_PATH = "database/college.db"
OUT_DIR  = "exports"
os.makedirs(OUT_DIR, exist_ok=True)

# Exact category names as stored in the database
DEF_CATS   = ["DEFRSEBC", "DEFSEBCS"]
GOPEN_CATS = ["GOPENH", "GOPENO", "GOPENS"]
ALL_CATS   = DEF_CATS + GOPEN_CATS

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Step 1: All (college_code, branch_name) that have at least one DEF row
ph = ",".join("?" for _ in DEF_CATS)
c.execute(f"""
    SELECT DISTINCT college_code, branch_name
    FROM cutoffs
    WHERE stage = 'I'
      AND category IN ({ph})
""", DEF_CATS)
def_pairs = set((row["college_code"], row["branch_name"]) for row in c.fetchall())
print(f"Unique (college, branch) pairs with DEF categories : {len(def_pairs)}")

# Step 2: Pull all relevant rows (DEF + GOPEN) for those pairs
ph2 = ",".join("?" for _ in ALL_CATS)
c.execute(f"""
    SELECT college_code, college_name, branch_code, branch_name,
           category, rank, percentile, seat_type
    FROM cutoffs
    WHERE stage = 'I'
      AND category IN ({ph2})
    ORDER BY college_code, branch_name, rank ASC
""", ALL_CATS)
raw_rows = c.fetchall()
conn.close()

# Step 3: Filter — keep DEF always; GOPEN only if pair is in def_pairs
filtered = []
for row in raw_rows:
    pair = (row["college_code"], row["branch_name"])
    if row["category"] in DEF_CATS:
        filtered.append(row)
    elif row["category"] in GOPEN_CATS and pair in def_pairs:
        filtered.append(row)

# Sort by rank ASC (best/lowest rank number first = highest rank first)
filtered.sort(key=lambda r: (r["rank"] if r["rank"] else 999999))

print(f"Total rows after filter                           : {len(filtered)}")

# Step 4: Write CSV
FIELDS = ["college_code", "college_name", "branch_code", "branch_name",
          "category", "rank", "percentile", "seat_type"]

csv_path = os.path.join(OUT_DIR, "cap_r1_def_sebc_with_gopen.csv")
with open(csv_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(FIELDS)
    for row in filtered:
        writer.writerow([row[col] for col in FIELDS])
print(f"[OK] CSV -> {csv_path}")

# Step 5: Write Excel with color coding
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "CAP R1 DEF-SEBC + GOPEN"

    # Header row
    header_fill = PatternFill("solid", fgColor="1F3864")
    header_font = Font(bold=True, color="FFFFFF")
    headers = ["College Code", "College Name", "Branch Code", "Branch Name",
               "Category", "Rank", "Percentile", "Seat Type"]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")

    # Color coding per category
    CAT_FILLS = {
        "DEFRSEBC":  PatternFill("solid", fgColor="FCE4D6"),  # orange  - DEF R SEBC
        "DEFSEBCS":  PatternFill("solid", fgColor="FFCCCC"),  # red-ish - DEF SEBC State
        "GOPENH":    PatternFill("solid", fgColor="E2EFDA"),  # green   - Home Univ Open
        "GOPENO":    PatternFill("solid", fgColor="DDEBF7"),  # blue    - Other Univ Open
        "GOPENS":    PatternFill("solid", fgColor="EBF3FB"),  # lt blue - State Open
    }

    for row_idx, row in enumerate(filtered, 2):
        fill = CAT_FILLS.get(row["category"])
        for col_idx, field in enumerate(FIELDS, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=row[field])
            if fill:
                cell.fill = fill
            cell.alignment = Alignment(horizontal="left")

    # Column widths
    col_widths = [14, 62, 13, 56, 12, 10, 12, 14]
    for i, width in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # Bold + freeze header
    ws.freeze_panes = "A2"

    # Add a legend sheet
    leg = wb.create_sheet("Legend")
    leg.column_dimensions["A"].width = 15
    leg.column_dimensions["B"].width = 45
    legend_data = [
        ("Category", "Meaning", "1F3864", "FFFFFF"),
        ("DEFRSEBC", "Defence Reserved - SEBC (Socially & Educationally Backward Class)", "FCE4D6", "000000"),
        ("DEFSEBCS", "Defence SEBC - State seats", "FFCCCC", "000000"),
        ("GOPENH",   "General Open - Home University seats", "E2EFDA", "000000"),
        ("GOPENO",   "General Open - Other University seats", "DDEBF7", "000000"),
        ("GOPENS",   "General Open - State seats", "EBF3FB", "000000"),
    ]
    for r_idx, (cat, meaning, bg, fg) in enumerate(legend_data, 1):
        c1 = leg.cell(row=r_idx, column=1, value=cat)
        c2 = leg.cell(row=r_idx, column=2, value=meaning)
        f = PatternFill("solid", fgColor=bg)
        font = Font(bold=(r_idx == 1), color=fg)
        c1.fill = f; c1.font = font
        c2.fill = f; c2.font = font

    xlsx_path = os.path.join(OUT_DIR, "cap_r1_def_sebc_with_gopen.xlsx")
    wb.save(xlsx_path)
    print(f"[OK] Excel -> {xlsx_path}")

except ImportError:
    print("[!] openpyxl not installed - only CSV was written")

# Step 6: Summary (ASCII only)
from collections import Counter
cat_counts = Counter(row["category"] for row in filtered)
print("\nCategory breakdown:")
print(f"  {'Category':<20} {'Rows':>6}")
print(f"  {'-'*27}")
for cat in DEF_CATS + GOPEN_CATS:
    cnt = cat_counts.get(cat, 0)
    print(f"  {cat:<20} {cnt:>6}")
print(f"  {'-'*27}")
print(f"  {'TOTAL':<20} {len(filtered):>6}")

# Show sample
print("\nSample rows (first 5 by rank):")
print(f"  {'Code':<6} {'Branch':<40} {'Cat':<12} {'Rank':>8}")
for row in filtered[:5]:
    print(f"  {row['college_code']:<6} {(row['branch_name'] or '')[:40]:<40} {row['category']:<12} {row['rank']:>8}")
