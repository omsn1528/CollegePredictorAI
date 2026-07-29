"""
College list for rank 67792, Defence quota, CS/AI/IT branches — v2 (fixed Excel styling)
2025-26 CAP Round I data

DEFOPENS  = Defence Open State Level
DEFRSEBC  = Defence Reserved SEBC (district-reserved variant)
DEFSEBCS  = Defence SEBC State Level

Chance logic (MHT CET rank: lower = better):
  cutoff_rank >= user_rank          → SAFE     (user qualifies easily)
  cutoff_rank in [user-8000, user)  → MODERATE (borderline)
  cutoff_rank < user_rank - 8000    → REACH
"""

import sqlite3, sys, os
sys.path.insert(0, '.')
from api.branch_groups import BRANCH_GROUPS
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

USER_RANK = 67792
STAGE     = "2025-I"
SEAT_TYPE = "State Level"

# ── Branch filter ──────────────────────────────────────────────────────────────
GROUPS_WANTED = [
    "Computer Engineering",
    "Computer Science",
    "AI / Data Science / ML",
    "Information Technology",
    "CS (AI/DS/ML/Cyber/IoT)",
]
wanted_branches = set()
for g in GROUPS_WANTED:
    wanted_branches.update(BRANCH_GROUPS.get(g, []))

# ── DB ─────────────────────────────────────────────────────────────────────────
conn = sqlite3.connect("database/college.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

def get_rank_pct(college_code, branch_code, category):
    c.execute("""
        SELECT rank, percentile FROM cutoffs
        WHERE stage=? AND college_code=? AND branch_code=?
          AND category=? AND seat_type=?
    """, (STAGE, college_code, branch_code, category, SEAT_TYPE))
    row = c.fetchone()
    return (row["rank"], round(row["percentile"], 4)) if row else (None, None)

def chance(rank):
    if rank is None:               return "N/A"
    if rank >= USER_RANK:          return "SAFE"
    if rank >= USER_RANK - 8000:   return "MODERATE"
    return "REACH"

# ── Fetch all college-branch combos ───────────────────────────────────────────
ph = ",".join("?" * len(wanted_branches))
c.execute(f"""
    SELECT DISTINCT
        ct.college_code,
        COALESCE(col.college_name, ct.college_name) AS college_name,
        ct.branch_code, ct.branch_name,
        col.region, col.district, col.college_type, col.autonomous
    FROM cutoffs ct
    LEFT JOIN colleges col ON ct.college_code = col.college_code
    WHERE ct.stage=? AND ct.seat_type=?
      AND ct.branch_name IN ({ph})
    ORDER BY col.region, ct.college_code, ct.branch_name
""", [STAGE, SEAT_TYPE] + list(wanted_branches))

combos = c.fetchall()

# ── Build rows ─────────────────────────────────────────────────────────────────
CHANCE_ORD = {"SAFE":0, "MODERATE":1, "REACH":2, "N/A":3}

file1, file2 = [], []

for row in combos:
    cc = row["college_code"]; cn = row["college_name"]
    bc = row["branch_code"];  bn = row["branch_name"]
    rg = row["region"] or ""; di = row["district"] or ""
    ct = row["college_type"] or ""; au = row["autonomous"] or ""

    def_o_r,  def_o_p  = get_rank_pct(cc, bc, "DEFOPENS")
    defrsebc_r, defrsebc_p = get_rank_pct(cc, bc, "DEFRSEBC")
    defsebcs_r, defsebcs_p = get_rank_pct(cc, bc, "DEFSEBCS")

    base = dict(code=cc, name=cn, branch=bn, region=rg,
                district=di, ctype=ct, auto=au)

    if def_o_r or defrsebc_r:
        file1.append({**base,
            "defopens_r":  def_o_r,   "defopens_p":  def_o_p,
            "defopens_c":  chance(def_o_r),
            "cat2_r":      defrsebc_r, "cat2_p":      defrsebc_p,
            "cat2_c":      chance(defrsebc_r),
            "cat2_label":  "DEFRSEBC"})

    if def_o_r or defsebcs_r:
        file2.append({**base,
            "defopens_r":  def_o_r,   "defopens_p":  def_o_p,
            "defopens_c":  chance(def_o_r),
            "cat2_r":      defsebcs_r, "cat2_p":      defsebcs_p,
            "cat2_c":      chance(defsebcs_r),
            "cat2_label":  "DEFSEBCS"})

conn.close()

def sort_rows(rows):
    return sorted(rows, key=lambda r: (
        min(CHANCE_ORD[r["defopens_c"]], CHANCE_ORD[r["cat2_c"]]),
        min(r["defopens_r"] or 999999, r["cat2_r"] or 999999)
    ))

file1 = sort_rows(file1)
file2 = sort_rows(file2)

# ── Excel helper ───────────────────────────────────────────────────────────────
HDR_FILL   = PatternFill("solid", fgColor="1E3A5F")
SAFE_FILL  = PatternFill("solid", fgColor="D1FAE5")
MOD_FILL   = PatternFill("solid", fgColor="FEF3C7")
REACH_FILL = PatternFill("solid", fgColor="FEE2E2")
NA_FILL    = PatternFill("solid", fgColor="F1F5F9")
CHN_COLORS = {"SAFE":"1DB954","MODERATE":"F59E0B","REACH":"EF4444","N/A":"94A3B8"}

thin   = Side(style="thin", color="CBD5E1")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

def row_bg(c1, c2):
    best = min(CHANCE_ORD.get(c1,3), CHANCE_ORD.get(c2,3))
    return [SAFE_FILL, MOD_FILL, REACH_FILL, NA_FILL][best]

def make_excel(rows, path, cat2):
    os.makedirs("exports", exist_ok=True)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "College List"

    # Info block
    info = [
        ("MHT-CET Defence Quota College List (2025-26 CAP Round I)", None),
        ("Your State Merit Rank:", USER_RANK),
        ("Defence Quota:", f"DEFOPENS + {cat2}"),
        ("Branch Preferences:", " | ".join(GROUPS_WANTED)),
        ("Seat Type:", "State Level only"),
        ("Chance Logic:",
         f"SAFE = cutoff >= {USER_RANK} | MODERATE = cutoff in [{USER_RANK-8000}–{USER_RANK}] | REACH = lower"),
        (None, None),
    ]
    for row_data in info:
        ws.append(list(row_data))

    ws["A1"].font  = Font(bold=True, size=13, color="FFFFFF")
    ws["A1"].fill  = HDR_FILL
    ws.merge_cells("A1:N1")
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    HDR_ROW = len(info) + 1

    # Headers
    headers = [
        "#", "College\nCode", "College Name", "Branch",
        "Region", "District", "College Type", "Autonomous",
        "DEFOPENS\nCutoff Rank", "DEFOPENS\nPercentile", "DEFOPENS\nChance",
        f"{cat2}\nCutoff Rank", f"{cat2}\nPercentile", f"{cat2}\nChance",
    ]
    ws.append(headers)
    ws.row_dimensions[HDR_ROW].height = 38
    for ci, h in enumerate(headers, 1):
        cell = ws.cell(row=HDR_ROW, column=ci)
        cell.value = h
        cell.fill  = HDR_FILL
        cell.font  = Font(bold=True, color="FFFFFF", size=9)
        cell.border = BORDER
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Data
    for i, r in enumerate(rows, 1):
        dr = [
            i, r["code"], r["name"], r["branch"],
            r["region"], r["district"], r["ctype"], r["auto"],
            r["defopens_r"] or "-", r["defopens_p"] or "-", r["defopens_c"],
            r["cat2_r"]     or "-", r["cat2_p"]     or "-", r["cat2_c"],
        ]
        ws.append(dr)
        ri = HDR_ROW + i
        bg = row_bg(r["defopens_c"], r["cat2_c"])
        for ci in range(1, 15):
            cell = ws.cell(row=ri, column=ci)
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            if ci in (11, 14):  # Chance columns
                chk = r["defopens_c"] if ci==11 else r["cat2_c"]
                cell.fill = PatternFill("solid", fgColor=CHN_COLORS[chk])
                cell.font = Font(bold=True, color="FFFFFF", size=9)
            else:
                cell.fill = bg
        # Left-align text
        for ci in (3, 4, 5):
            ws.cell(row=ri, column=ci).alignment = Alignment(
                horizontal="left", vertical="center", wrap_text=True)

    # Column widths
    col_w = [4, 9, 44, 38, 18, 14, 22, 12, 14, 13, 12, 14, 13, 12]
    for ci, w in enumerate(col_w, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    # Freeze panes after header
    ws.freeze_panes = ws.cell(row=HDR_ROW+1, column=1)

    # Add auto-filter
    ws.auto_filter.ref = f"A{HDR_ROW}:N{HDR_ROW + len(rows)}"

    wb.save(path)
    print(f"Saved: {path}  ({len(rows)} rows)")
    return rows

# ── Generate ───────────────────────────────────────────────────────────────────
f1 = make_excel(file1, "exports/DEF_CollegeList_File1_DEFOPENS_DEFRSEBC.xlsx", "DEFRSEBC")
f2 = make_excel(file2, "exports/DEF_CollegeList_File2_DEFOPENS_DEFSEBCS.xlsx", "DEFSEBCS")

# ── Print summaries ────────────────────────────────────────────────────────────
for label, rows, c2 in [
    ("FILE 1: DEFOPENS + DEFRSEBC", f1, "cat2_r"),
    ("FILE 2: DEFOPENS + DEFSEBCS", f2, "cat2_r"),
]:
    safe = [r for r in rows if "SAFE" in (r["defopens_c"], r["cat2_c"])]
    mod  = [r for r in rows if r not in safe and "MODERATE" in (r["defopens_c"], r["cat2_c"])]
    print(f"\n{'='*70}")
    print(f"  {label}")
    print(f"  Total: {len(rows)}  |  SAFE: {len(safe)}  |  MODERATE: {len(mod)}")
    print(f"{'='*70}")
    print(f"  {'#':<3} {'Code':<6} {'College':<38} {'Branch':<28} {'DEF_OPEN':>9} {c2.upper()[:8]:>9}")
    print(f"  {'-'*3} {'-'*6} {'-'*38} {'-'*28} {'-'*9} {'-'*9}")
    for i, r in enumerate(safe[:20], 1):
        print(f"  {i:<3} [{r['code']}] {r['name'][:37]:<37} {r['branch'][:27]:<27} {str(r['defopens_r'] or 'N/A'):>9} {str(r['cat2_r'] or 'N/A'):>9}")
