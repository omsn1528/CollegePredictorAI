"""
Professional CAP Counselor Report — Prathmesh Rajendra Garad
=======================================================
Merit Rank: 158601 | Percentile: 55.6712077 | SEBC | Pune & Mumbai Regions
Branch: Mechanical & Related
Output: exports/Prathmesh_Mech_Pune_Mumbai_CAP_Report.pdf

SINGLE CONTINUOUS PREFERENCE LIST — no separate Dream/Reach/Safe sections.
Ordered exactly as expert counsellor would fill the CAP Option Form.
"""

import sqlite3, sys, os
sys.path.insert(0, ".")
from api.branch_groups import BRANCH_GROUPS

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                 Paragraph, Spacer, HRFlowable, PageBreak)
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# ─────────────────────────────────────────────────────────────────────────────
USER_PCT   = 55.6712077
USER_MERIT = 158601
STAGE      = "2025-I"
OUT_PATH   = "exports/Prathmesh_Mech_Pune_Mumbai_CAP_Report.pdf"

REGIONS = ["Pune Region", "Mumbai Region"]

MECH_BRANCHES = [
    "Mechanical Engineering",
    "Mechanical Engineering Automobile",
    "Mechanical Engineering[Sandwich]",
    "Mechanical & Automation Engineering",
    "Mechanical and Automation Engineering",
    "Mechanical and Mechatronics Engineering (Additive Manufacturing)",
    "Mechatronics Engineering",
    "MECHANICAL AND RAIL ENGINEERING",
    "Automobile Engineering",
    "Production Engineering",
    "Production Engineering[Sandwich]",
    "Manufacturing Science and Engineering",
    "Robotics and Automation",
    "Automation and Robotics",
    "Robotics and Artificial Intelligence",
    "Industrial Engineering",
    "Mechanical and Mechatronics Engineering",
]

BRANCH_PRIO = {
    "Mechanical Engineering": 1,
    "Automobile Engineering": 2,
    "Mechanical Engineering Automobile": 2,
    "Production Engineering": 3,
    "Production Engineering[Sandwich]": 3,
    "Manufacturing Science and Engineering": 4,
    "Industrial Engineering": 5,
    "Mechatronics Engineering": 6,
    "Mechanical and Mechatronics Engineering": 6,
    "Mechanical and Mechatronics Engineering (Additive Manufacturing)": 6,
    "Robotics and Automation": 7,
    "Automation and Robotics": 7,
    "Robotics and Artificial Intelligence": 7,
    "Mechanical & Automation Engineering": 8,
    "Mechanical and Automation Engineering": 8,
    "Mechanical Engineering[Sandwich]": 9,
    "MECHANICAL AND RAIL ENGINEERING": 10,
}

# Prestige ranking
PRESTIGE = {
    3012: 100, 3014: 100, 3199: 98, 3003: 100, 3001: 100, 6023: 98, 6007: 95, 6036: 92,
    1002: 88,  4001: 85,  2020: 85, 5004: 82, 3042: 78,
    6004: 80,  4004: 75,  6278: 72, 6276: 72, 6175: 68,
    6250: 68,  6284: 65,  6187: 65, 5330: 62, 1101: 60,
    6298: 58,  6184: 58,  6203: 55, 6317: 54, 6270: 52,
    6206: 50,  6632: 50,  6769: 50, 6185: 48, 3190: 65,
    6283: 65,  6138: 48,  6028: 55, 3181: 85, 3182: 80,
    3184: 75, 3190: 85, 3201: 70
}

TYPE_SCORE = {
    "Government Autonomous": 95,
    "Government":            90,
    "University Department": 85,
    "Government Aided":      78,
    "Private Autonomous":    70,
    "Private":               50,
}

def quality_score(cc, ctype, auto):
    base = TYPE_SCORE.get(ctype, 40)
    if auto and "autonomous" in str(auto).lower():
        base += 8
    return base + PRESTIGE.get(cc, 0)

# ── Chance label ──────────────────────────────────────────────────────────────
def chance_label(sebc_pct):
    if sebc_pct is None:
        return "Check Seat Matrix"
    diff = sebc_pct - USER_PCT
    if diff > 20:   return "Dream (Low)"
    if diff > 8:    return "Reach (Low-Mod)"
    if diff > 0:    return "Competitive (Mod)"
    if diff > -10:  return "High Chance"
    if diff > -25:  return "Very High"
    return               "Guaranteed"

CHANCE_COLORS = {
    "Dream (Low)":       (colors.HexColor("#FEE2E2"), colors.HexColor("#991B1B")),
    "Reach (Low-Mod)":   (colors.HexColor("#FFEDD5"), colors.HexColor("#C2410C")),
    "Competitive (Mod)": (colors.HexColor("#FEF3C7"), colors.HexColor("#92400E")),
    "High Chance":       (colors.HexColor("#DBEAFE"), colors.HexColor("#1D4ED8")),
    "Very High":         (colors.HexColor("#D1FAE5"), colors.HexColor("#065F46")),
    "Guaranteed":        (colors.HexColor("#A7F3D0"), colors.HexColor("#064E3B")),
    "Check Seat Matrix": (colors.HexColor("#F1F5F9"), colors.HexColor("#64748B")),
}

# ── DB Query ──────────────────────────────────────────────────────────────────
conn = sqlite3.connect("database/college.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

ph = ",".join("?" * len(MECH_BRANCHES))
dph = ",".join("?" * len(REGIONS))

c.execute(f"""
    SELECT DISTINCT
        ct.college_code,
        COALESCE(col.college_name, ct.college_name) AS college_name,
        ct.branch_code,
        ct.branch_name,
        col.region,
        col.district,
        col.college_type,
        col.autonomous,
        col.home_university
    FROM cutoffs ct
    LEFT JOIN colleges col ON ct.college_code = col.college_code
    WHERE ct.stage='2025-I'
      AND ct.branch_name IN ({ph})
      AND col.region IN ({dph})
    ORDER BY ct.college_code, ct.branch_name
""", MECH_BRANCHES + REGIONS)

combos = c.fetchall()
print(f"Found {len(combos)} college-branch combos in Pune & Mumbai Region.")

# ── Build rows ────────────────────────────────────────────────────────────────
rows = []
for r in combos:
    cc = r["college_code"]; cn = r["college_name"]
    bc = r["branch_code"];  bn = r["branch_name"]
    ct = r["college_type"] or "Private"
    au = r["autonomous"] or "Non-Autonomous"
    di = r["district"] or r["region"]

    # SEBC cutoffs
    c.execute("""
        SELECT category, rank, percentile, seat_type FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_code=?
          AND category IN ('GSEBCH','GSEBCS','GSEBCO')
        ORDER BY CASE category WHEN 'GSEBCH' THEN 1 WHEN 'GSEBCS' THEN 2 ELSE 3 END,
                 percentile ASC
    """, (cc, bc))
    sebc = c.fetchall()

    if not sebc:
        continue

    best = sebc[0]
    sebc_pct  = best["percentile"]
    sebc_rank = best["rank"]
    sebc_cat  = best["category"]
    seat_lbl = {"GSEBCH": "Home Univ", "GSEBCS": "State Level", "GSEBCO": "Other Univ"}.get(sebc_cat, sebc_cat)

    intake = 120 if cc in (3012, 3014, 3003, 6175, 6250, 6187, 5330, 6276, 6278, 6252) else 60
    sebc_seats_est = int(intake * 0.10)

    qs = quality_score(cc, ct, au)
    bp = BRANCH_PRIO.get(bn, 50)
    ch = chance_label(sebc_pct)

    rows.append({
        "code": cc, "name": cn, "branch": bn, "branch_code": bc,
        "dist": di, "type": ct, "auto": au,
        "sebc_pct": sebc_pct, "sebc_rank": sebc_rank,
        "sebc_cat": sebc_cat, "seat_lbl": seat_lbl,
        "intake": intake, "sebc_seats": sebc_seats_est,
        "qs": qs, "bp": bp, "chance": ch,
    })

conn.close()

# ── SORT: Descending SEBC cutoff (99% first → 0% last) ──────────────────────
rows.sort(key=lambda r: (-(r["sebc_pct"] or 0), -r["qs"], r["bp"]))

print(f"Total sorted options: {len(rows)}")

# ─────────────────────────────────────────────────────────────────────────────
# PDF GENERATION
# ─────────────────────────────────────────────────────────────────────────────
PAGE = landscape(A4)
W, H = PAGE

C_NAVY    = colors.HexColor("#1E3A5F")
C_WHITE   = colors.white
C_GREY    = colors.HexColor("#64748B")
C_GOLD    = colors.HexColor("#F59E0B")
C_ALT     = colors.HexColor("#F8FAFC")

def ps(name, **kw):
    defaults = dict(fontName="Helvetica", fontSize=8.5, textColor=C_NAVY)
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)

ST_H2   = ps("h2", fontName="Helvetica-Bold", fontSize=11, spaceAfter=3)
ST_BODY = ps("body", fontSize=8.5, leading=12)
ST_NOTE = ps("note", fontName="Helvetica-Oblique", fontSize=7, textColor=C_GREY, alignment=TA_CENTER)

def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(C_NAVY)
    canvas.rect(0, H - 28*mm, W, 28*mm, fill=1, stroke=0)
    canvas.setFillColor(C_GOLD)
    canvas.rect(0, H - 30*mm, W, 2*mm, fill=1, stroke=0)
    canvas.setFillColor(C_WHITE)
    canvas.setFont("Helvetica-Bold", 13)
    canvas.drawCentredString(W/2, H - 13*mm,
        "MHT-CET 2026 — Professional CAP Counselor Report — Pune & Mumbai Mech Colleges")
    canvas.setFont("Helvetica", 8.5)
    canvas.drawCentredString(W/2, H - 20*mm,
        "Candidate: PRATHMESH RAJENDRA GARAD  |  Merit No: 158601  |  SEBC Category  |  Percentile: 55.6712  |  Branch: Mechanical & Related")
    canvas.setFillColor(C_GREY)
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(W/2, 8*mm,
        f"Page {doc.page}  |  Data: Official 2025-26 CAP Round I Cutoffs  |  GSEBCH = Home University SEBC  |  For Reference Only")
    canvas.setStrokeColor(C_GOLD)
    canvas.setLineWidth(0.8)
    canvas.line(15*mm, 13*mm, W-15*mm, 13*mm)
    canvas.restoreState()

os.makedirs("exports", exist_ok=True)
doc = SimpleDocTemplate(
    OUT_PATH, pagesize=PAGE,
    leftMargin=10*mm, rightMargin=10*mm,
    topMargin=34*mm, bottomMargin=18*mm,
    title="CAP Counselor Report — Prathmesh Garad (Mech Pune & Mumbai)",
    author="MHT-CET Admission Counselor System",
)

story = []

profile_rows = [
    [Paragraph("<b>Candidate Name</b>", ST_BODY), Paragraph("PRATHMESH RAJENDRA GARAD", ST_BODY),
     Paragraph("<b>Application ID</b>", ST_BODY), Paragraph("EN26386627", ST_BODY)],
    [Paragraph("<b>State Merit Rank</b>", ST_BODY), Paragraph("158,601", ST_BODY),
     Paragraph("<b>MHT-CET Percentile</b>", ST_BODY), Paragraph("55.6712077", ST_BODY)],
    [Paragraph("<b>Category</b>", ST_BODY), Paragraph("SEBC → GSEBCH / GSEBCS / GSEBCO Seats", ST_BODY),
     Paragraph("<b>Gender</b>", ST_BODY), Paragraph("Male", ST_BODY)],
    [Paragraph("<b>Branch Focus</b>", ST_BODY), Paragraph("Mechanical, Automobile, Production, Manufacturing, Industrial, Mechatronics, Robotics", ST_BODY),
     Paragraph("<b>Location</b>", ST_BODY), Paragraph("Pune Region & Mumbai Region", ST_BODY)],
    [Paragraph("<b>SEBC Advantage</b>", ST_BODY), Paragraph("Home University (GSEBCH) gives LOWER cutoff for Pune-region colleges", ST_BODY),
     Paragraph("<b>Effective Range</b>", ST_BODY), Paragraph("45% to 65% cutoff zone is your primary competitive bracket", ST_BODY)],
]
profile_table = Table(profile_rows, colWidths=[40*mm, 100*mm, 40*mm, 100*mm])
profile_table.setStyle(TableStyle([
    ("GRID", (0,0), (-1,-1), 0.3, colors.HexColor("#CBD5E1")),
    ("BOX", (0,0), (-1,-1), 0.8, C_NAVY),
    ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#EFF6FF")),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
    ("LEFTPADDING", (0,0), (-1,-1), 4),
]))
story.append(profile_table)
story.append(Spacer(1, 3*mm))

obs = [
    "✅ SEBC Category — Eligible for GSEBCH (Home University) SEBC seats with lower cutoffs across Pune colleges.",
    f"📊 Effective admission window: Colleges with SEBC cutoff ≈ 45%–65% are your competitive zone. Below 45% = High/Very High chance.",
    "🎯 Ordering Strategy: List starts from premier dream colleges (VJTI, COEP, SPCE, Walchand) → moves naturally to target/safe colleges.",
    "⚠️  This is ONE CONTINUOUS list — fill CAP option form exactly in this sequence. Do NOT reorder. Every position matters.",
    "📋 Covers all Pune Region and Mumbai Region colleges offering Mechanical/Automobile/Production/Mechatronics branches.",
    "🏫 College ordering uses Highest SEBC Cutoff Percentile first → ensures most competitive colleges are placed at the top.",
]
obs_data = [[Paragraph("📌 COUNSELOR NOTES", ps("oh", fontName="Helvetica-Bold", fontSize=9, textColor=C_NAVY))]] + \
           [[Paragraph(o, ps("oi", fontSize=7.5, textColor=C_NAVY, leading=11))] for o in obs]
obs_table = Table(obs_data, colWidths=[W - 22*mm])
obs_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (0,0), colors.HexColor("#DBEAFE")),
    ("BACKGROUND", (0,1), (0,-1), colors.HexColor("#F0F9FF")),
    ("BOX", (0,0), (-1,-1), 0.8, C_NAVY),
    ("TOPPADDING", (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 2),
    ("LEFTPADDING", (0,0), (-1,-1), 5),
]))
story.append(obs_table)
story.append(Spacer(1, 3*mm))

total = len(rows)
story.append(Paragraph(
    f"<b>Total Preferences: {total}</b>  |  Single continuous list — exactly as to fill the CAP Option Form",
    ps("sum", fontSize=8, spaceAfter=2)))
story.append(HRFlowable(width="100%", thickness=1.5, color=C_NAVY, spaceAfter=3*mm))

COL_W = [8*mm, 11*mm, 68*mm, 52*mm, 16*mm, 18*mm, 17*mm, 13*mm, 22*mm, 22*mm, 30*mm]

def hp(text):
    return Paragraph(f"<b>{text}</b>",
        ps("th", fontName="Helvetica-Bold", fontSize=7.5, textColor=C_WHITE, alignment=TA_CENTER))

def cp(text, align=TA_CENTER, bold=False, size=7.5, color=C_NAVY):
    fn = "Helvetica-Bold" if bold else "Helvetica"
    return Paragraph(str(text),
        ps("td", fontName=fn, fontSize=size, textColor=color, alignment=align))

HDR = [
    hp("Pref\nNo."), hp("Inst\nCode"), hp("College Name"), hp("Branch Name"),
    hp("District"), hp("Inst\nType"), hp("SEBC\nSeat Type"),
    hp("SEBC\nSeats"), hp("Cutoff\nPercentile"), hp("Cutoff\nMerit Rank"), hp("Admission\nChance"),
]

table_data = [HDR]
table_cmds = [
    ("BACKGROUND",    (0,0), (-1,0),  C_NAVY),
    ("GRID",          (0,0), (-1,-1), 0.25, colors.HexColor("#CBD5E1")),
    ("BOX",           (0,0), (-1,-1), 0.8,  C_NAVY),
    ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING",    (0,0), (-1,-1), 2),
    ("BOTTOMPADDING", (0,0), (-1,-1), 2),
    ("LEFTPADDING",   (0,0), (-1,-1), 2),
    ("RIGHTPADDING",  (0,0), (-1,-1), 2),
    ("ROWBACKGROUNDS",(0,1), (-1,-1), [C_WHITE, C_ALT]),
]

type_short = {
    "Government Autonomous": "Govt Auto",
    "Government":            "Government",
    "University Department": "Univ Dept",
    "Government Aided":      "Govt Aided",
    "Private Autonomous":    "Pvt Auto",
    "Private":               "Private",
}

CHANCE_ROW_BG = {
    "Dream (Low)":       colors.HexColor("#FFF5F5"),
    "Reach (Low-Mod)":   colors.HexColor("#FFF7ED"),
    "Competitive (Mod)": colors.HexColor("#FFFBEB"),
    "High Chance":       colors.HexColor("#EFF6FF"),
    "Very High":         colors.HexColor("#F0FDF4"),
    "Guaranteed":        colors.HexColor("#ECFDF5"),
    "Check Seat Matrix": colors.HexColor("#F8FAFC"),
}

for i, row in enumerate(rows, 1):
    pct_str  = f"{row['sebc_pct']:.4f}%" if row["sebc_pct"] else "N/A"
    rank_str = f"{row['sebc_rank']:,}" if row["sebc_rank"] else "N/A"
    ch = row["chance"]
    ch_bg, ch_tc = CHANCE_COLORS.get(ch, (colors.HexColor("#F1F5F9"), C_GREY))
    row_bg = CHANCE_ROW_BG.get(ch, C_WHITE)
    ts = type_short.get(row["type"], row["type"][:10])

    dr = [
        cp(f"<b>{i}</b>", bold=True),
        cp(str(row["code"])),
        cp(row["name"], align=TA_LEFT),
        cp(row["branch"], size=7, align=TA_LEFT),
        cp(row["dist"], size=7),
        cp(ts, size=6.5),
        cp(row["seat_lbl"], size=7),
        cp(str(row["sebc_seats"])),
        cp(pct_str, bold=True),
        cp(rank_str, bold=True, color=colors.HexColor("#1D4ED8")),
        Paragraph(f"<b>{ch}</b>",
            ps("cc", fontName="Helvetica-Bold", fontSize=7, textColor=ch_tc, alignment=TA_CENTER)),
    ]
    table_data.append(dr)

    for col_idx in range(0, 10):
        table_cmds.append(("BACKGROUND", (col_idx, i), (col_idx, i), row_bg))
    table_cmds.append(("BACKGROUND", (10, i), (10, i), ch_bg))

main_table = Table(table_data, colWidths=COL_W, repeatRows=1)
main_table.setStyle(TableStyle(table_cmds))
story.append(main_table)

story.append(Spacer(1, 5*mm))
story.append(Paragraph(
    "★ How to Read This List: Fill your CAP Option Form in EXACTLY this order — Preference 1 at the top, down to the last preference. "
    "The system will allot your HIGHEST possible preference where your merit rank matches the SEBC cutoff. "
    "Having Dream options at the top costs nothing — they act as a free shot at premium colleges. "
    "SEBC Seats are estimated at 10% of total MS intake (GSEBCH = Home University seats, GSEBCS = State Level SEBC). "
    "All cutoffs are 2025-26 CAP Round I official Stage-I closing percentiles. "
    "Verify every Institute Code on mahacet.org before submitting. "
    "This report is for guidance only — confirm all data on official DTE Maharashtra portal.",
    ST_NOTE))

doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(f"\nPDF saved: {OUT_PATH}")
