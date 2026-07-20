"""
College list for Prathamesh — Single Sheet Version.
Mechanical Engineering, Pune Region, SEBC, 56 percentile, Round I + II.
"""

import sqlite3, os, openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

DB_PATH  = "database/college.db"
OUT_DIR  = "exports"
OUT_FILE = os.path.join(OUT_DIR, "Prathamesh_Colleges_FINAL.xlsx")
os.makedirs(OUT_DIR, exist_ok=True)

PERCENTILE    = 56.0
SEBC_CATS     = ["GSEBCH", "GSEBCS", "GSEBCO"]
MECH_BRANCHES = [
    "Mechanical Engineering",
    "Mechanical Engineering Automobile",
    "Mechanical Engineering[Sandwich]",
    "Mechanical & Automation Engineering",
    "Mechanical and Automation Engineering",
    "Mechanical and Mechatronics Engineering (Additive Manufacturing)",
    "Mechatronics Engineering",
    "Automobile Engineering",
    "Manufacturing Science and Engineering",
    "Production Engineering",
    "Production Engineering[Sandwich]",
]
REGION        = "Pune Region"
REACH_BUFFER  = 5.0

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
c = conn.cursor()

ph1 = ",".join("?" for _ in SEBC_CATS)
ph2 = ",".join("?" for _ in MECH_BRANCHES)

c.execute(f"""
    SELECT ct.stage, ct.college_code, ct.college_name, ct.branch_name,
           ct.category, ct.rank, ct.percentile AS cutoff,
           col.district, col.college_type, col.autonomous
    FROM   cutoffs  ct
    JOIN   colleges col ON ct.college_code = col.college_code
    WHERE  ct.category    IN ({ph1})
      AND  ct.branch_name IN ({ph2})
      AND  col.region      = ?
      AND  ct.percentile  <= ?
    ORDER BY ct.percentile DESC, ct.stage ASC, ct.college_name ASC
""", SEBC_CATS + MECH_BRANCHES + [REGION, PERCENTILE + REACH_BUFFER])
rows = c.fetchall()
conn.close()

def chance(cutoff):
    d = PERCENTILE - cutoff
    if d >= 3:   return "Safe"
    elif d >= 0: return "Moderate"
    else:        return "Reach"

def bg(ch): return {"Safe":"C6EFCE","Moderate":"FFEB9C","Reach":"FFC7CE"}[ch]

# ── Styles ────────────────────────────────────────────────────────────────────
thin   = Side(style="thin", color="BFBFBF")
bdr    = Border(left=thin, right=thin, top=thin, bottom=thin)
H_FILL = PatternFill("solid", fgColor="1F3864")
H_FONT = Font(bold=True, color="FFFFFF", size=10, name="Calibri")

def cell(ws, r, c_, val, bold=False, sz=10, color="000000", bg_=None,
         align="left", wrap=False, border=True):
    cel = ws.cell(row=r, column=c_, value=val)
    cel.font      = Font(bold=bold, size=sz, color=color, name="Calibri")
    cel.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)
    if bg_:  cel.fill = PatternFill("solid", fgColor=bg_)
    if border: cel.border = bdr
    return cel

# ── Workbook ──────────────────────────────────────────────────────────────────
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Prathamesh - College List"
ws.sheet_view.showGridLines = False

# ── Title block (rows 1-5) ───────────────────────────────────────────────────
ws.merge_cells("A1:N1")
t = ws.cell(row=1, column=1,
            value="  MHT-CET 2025  |  College List for Prathamesh  |  Mechanical Engineering  |  Pune Region  |  SEBC  |  Percentile: 56.0%")
t.font      = Font(bold=True, size=14, color="FFFFFF", name="Calibri")
t.fill      = PatternFill("solid", fgColor="1F3864")
t.alignment = Alignment(horizontal="left", vertical="center")
ws.row_dimensions[1].height = 32

info_row = [
    "Category: General SEBC (GSEBCH / GSEBCS / GSEBCO)",
    "Region: Pune Region only",
    "Branches: Mechanical Engg & related (11 branches)",
    "Rounds: CAP Round I + Round II (2025)",
]
# Write info as a single merged row 2
ws.merge_cells("A2:N2")
info_cell = ws.cell(row=2, column=1,
    value="   ".join(info_row))
info_cell.font      = Font(size=9, color="1F3864", name="Calibri")
info_cell.fill      = PatternFill("solid", fgColor="D8E4F0")
info_cell.alignment = Alignment(horizontal="left", vertical="center")
ws.row_dimensions[2].height = 16

# Legend as single merged row 3
ws.merge_cells("A3:N3")
leg_cell = ws.cell(row=3, column=1,
    value="  SAFE = Cutoff 3+% below your score (strong chance)     "
          "MODERATE = Cutoff 0-3% below (good chance)     "
          "REACH = Cutoff above 56% (apply, may still get admission)")
leg_cell.font      = Font(size=9, bold=True, color="1F3864", name="Calibri")
leg_cell.fill      = PatternFill("solid", fgColor="FFF2CC")
leg_cell.alignment = Alignment(horizontal="left", vertical="center")
ws.row_dimensions[3].height = 16

ws.row_dimensions[4].height = 4  # spacer


# ── Column headers (row 5) ────────────────────────────────────────────────────
COLS = [
    ("No.",         5),  ("Round",      8),  ("Code",      7),
    ("College Name",52), ("Branch",    42),  ("Category", 10),
    ("District",   14),  ("Type",      12),  ("Auto.",    10),
    ("Cutoff %",   10),  ("Your %",     8),  ("Gap",       7),
    ("Chance",     10),  ("Rank",       9),
]
for ci,(h,w) in enumerate(COLS,1):
    c_ = ws.cell(row=5,column=ci,value=h)
    c_.fill      = H_FILL
    c_.font      = H_FONT
    c_.alignment = Alignment(horizontal="center",vertical="center")
    c_.border    = bdr
    ws.column_dimensions[get_column_letter(ci)].width = w
ws.row_dimensions[5].height = 22

# ── Data rows (from row 6) ─────────────────────────────────────────────────────
ROUND_FILL = {"I": "EBF3FB", "II": "F2EBFB"}  # light blue / light purple tint for round

for idx, row in enumerate(rows, 1):
    ch   = chance(row["cutoff"])
    diff = round(PERCENTILE - row["cutoff"], 2)
    row_fill = bg(ch)
    r = idx + 5

    vals = [
        (idx,          "center"),
        (f"Round {row['stage']}", "center"),
        (row["college_code"],    "center"),
        (row["college_name"],    "left"),
        (row["branch_name"],     "left"),
        (row["category"],        "center"),
        (row["district"] or "",  "center"),
        (row["college_type"] or "","center"),
        (row["autonomous"] or "", "center"),
        (row["cutoff"],          "center"),
        (PERCENTILE,             "center"),
        (diff,                   "center"),
        (ch,                     "center"),
        (row["rank"],            "center"),
    ]

    for ci,(val,aln) in enumerate(vals,1):
        c_ = ws.cell(row=r, column=ci, value=val)
        c_.fill      = PatternFill("solid", fgColor=row_fill)
        c_.font      = Font(bold=(ci==13), size=9,
                           color={"Safe":"375623","Moderate":"7D6608","Reach":"9C0006"}[ch] if ci==13 else "000000",
                           name="Calibri")
        c_.alignment = Alignment(horizontal=aln, vertical="center",
                                 wrap_text=(ci in [4,5]))
        c_.border    = bdr
    ws.row_dimensions[r].height = 28 if len(str(row["college_name"]))>60 else 20

# ── Stats footer ──────────────────────────────────────────────────────────────
fr = len(rows) + 7
ws.merge_cells(start_row=fr, start_column=1, end_row=fr, end_column=14)
r1 = [x for x in rows if x["stage"]=="I"]
r2 = [x for x in rows if x["stage"]=="II"]
s1 = sum(1 for x in r1 if chance(x["cutoff"])=="Safe")
m1 = sum(1 for x in r1 if chance(x["cutoff"])=="Moderate")
rc1= sum(1 for x in r1 if chance(x["cutoff"])=="Reach")
s2 = sum(1 for x in r2 if chance(x["cutoff"])=="Safe")
m2 = sum(1 for x in r2 if chance(x["cutoff"])=="Moderate")
rc2= sum(1 for x in r2 if chance(x["cutoff"])=="Reach")
summary_text = (
    f"TOTAL: {len(rows)} colleges  |  "
    f"Round I: {len(r1)} (Safe:{s1}  Moderate:{m1}  Reach:{rc1})  |  "
    f"Round II: {len(r2)} (Safe:{s2}  Moderate:{m2}  Reach:{rc2})"
)
sc = ws.cell(row=fr, column=1, value=summary_text)
sc.font      = Font(bold=True, size=10, color="FFFFFF", name="Calibri")
sc.fill      = PatternFill("solid", fgColor="1F3864")
sc.alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[fr].height = 22

# Freeze header
ws.freeze_panes = "A6"

wb.save(OUT_FILE)
print(f"[OK] Saved: {OUT_FILE}")
print(f"     Rows: {len(rows)}  (R1:{len(r1)} R2:{len(r2)})")
print(f"     Safe:{s1+s2}  Moderate:{m1+m2}  Reach:{rc1+rc2}")
