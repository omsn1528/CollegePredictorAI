"""
Merged DEF Quota College List — PDF Generator (Pune and Mumbai only)
==================================================================
Rank 67792 | Defence Quota | CS / AI / IT branches
2025-26 CAP Round I — Official PDF data

Colleges ranked by QUALITY (Government > Aided > Private, + prestige score)
NOT by cutoff rank.
Only includes colleges in Pune Region & Mumbai Region.

Output: exports/DEF_MergedCollegeList_Pune_Mumbai_Ranked.pdf
"""

import sqlite3, sys, os
sys.path.insert(0, ".")
from api.branch_groups import BRANCH_GROUPS

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import mm, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                 Paragraph, Spacer, HRFlowable,
                                 KeepTogether, PageBreak)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.pdfbase import pdfmetrics

# ─────────────────────────────────────────────────────────────────────────────
USER_RANK  = 67792
STAGE      = "2025-I"
SEAT_TYPE  = "State Level"
OUT_PATH   = "exports/DEF_MergedCollegeList_Pune_Mumbai_Ranked.pdf"

# ── Branch filter ─────────────────────────────────────────────────────────────
GROUPS_WANTED = [
    "AI / Data Science / ML",
    "Computer Science",
    "Computer Engineering",
    "Information Technology",
    "CS (AI/DS/ML/Cyber/IoT)",
]
wanted_branches = set()
for g in GROUPS_WANTED:
    wanted_branches.update(BRANCH_GROUPS.get(g, []))

# ── College Quality Scoring ───────────────────────────────────────────────────
# Base score by college_type (from DB)
TYPE_SCORE = {
    "Government Autonomous":  98,
    "Government":             95,
    "University Department":  88,
    "Government Aided":       80,
    "Deemed University":      65,
    "Private":                45,
}

# Known prestigious Maharashtra engineering colleges (code → prestige bonus)
PRESTIGE = {
    # ── Tier 1: Premier Government / Autonomous ───────────────────────────────
    3003: 100,   # COEP Technological University (formerly Govt College Pune)
    3001: 100,   # VJTI Mumbai
    2020:  92,   # SGGS Nanded (Govt)
    6036:  90,   # Govt College of Engineering, Kolhapur
    1004:  88,   # Govt College of Engineering, Nagpur
    1002:  87,   # Govt College of Engineering, Amravati
    5004:  85,   # Govt College of Engineering, Jalgaon
    4001:  85,   # Govt College of Engineering, Aurangabad (Dr BAMU)
    6283:  82,   # Annasaheb Dange College of Engg & Tech, Ashta (Govt Aided Auto)
    6023:  80,   # Walchand College of Engineering, Sangli (Govt Aided Auto)
    # ── Tier 2: Top Private Autonomous ──────────────────────────────────────
    6252:  75,   # PICT Pune
    6276:  73,   # MIT College of Engineering, Pune
    6282:  72,   # Symbiosis Institute of Technology
    3190:  70,   # Terna Engineering College, Navi Mumbai
    6250:  68,   # DY Patil, Akurdi
    6187:  67,   # Sinhgad Academy, Kondhwa
    6185:  65,   # Sinhgad Institute of Technology, Lonavala
    6184:  65,   # KJ Trinity, Yeola (Nashik)
    6284:  64,   # Kamalnayan Bajaj, Baramati
    5151:  63,   # MET Bhujbal, Nashik
    4167:  62,   # Yeshwantrao Chavan, Hingoli
    6298:  60,   # Zeal College, Pune
    6317:  60,   # Sharad Institute, Yadrav
    3194:  58,   # Vidyavardhini, Vasai
    3477:  56,   # CSM Institute, Ahmednagar
    6222:  55,   # Dattajirao Kadam, Warananagar
    6273:  54,   # BRA Charitable Trust, Nashik
    6834:  54,   # DY Patil, Navi Mumbai
    3175:  52,   # MGM Nanded
    3187:  52,   # Datta Meghe, Wardha
    6270:  50,   # Karmaveer Bhaurao Patil, Islampur
    6156:  50,   # MMM College, Pune
    5330:  48,   # PVG COE, Pune
    1130:  45,   # Vision Buldhana
    5162:  45,   # Amrutvahini, Sangamner
    6759:  44,   # Shree Ramchandra, Hinjawadi
}

def quality_score(college_code, college_type, autonomous):
    base  = TYPE_SCORE.get(college_type, 40)
    auto  = 8 if autonomous and "autonomous" in str(autonomous).lower() else 0
    prest = PRESTIGE.get(college_code, 0)
    return base + auto + prest

# ── Chance logic ──────────────────────────────────────────────────────────────
def chance(rank):
    if rank is None:              return "N/A"
    if rank >= USER_RANK:         return "SAFE"
    if rank >= USER_RANK - 8000:  return "MODERATE"
    return "REACH"

CHANCE_ORDER = {"SAFE": 0, "MODERATE": 1, "REACH": 2, "N/A": 3}

def best_chance(*ranks):
    return min((CHANCE_ORDER[chance(r)] for r in ranks), default=3)

# ── DB Query ──────────────────────────────────────────────────────────────────
conn = sqlite3.connect("database/college.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

def get_rp(cc, bc, cat):
    c.execute("""SELECT rank, percentile FROM cutoffs
                 WHERE stage=? AND college_code=? AND branch_code=?
                   AND category=? AND seat_type=?""",
              (STAGE, cc, bc, cat, SEAT_TYPE))
    row = c.fetchone()
    return (row["rank"], round(row["percentile"], 2)) if row else (None, None)

ph = ",".join("?" * len(wanted_branches))
# Filter specifically for Pune Region and Mumbai Region, excluding outlying districts (Sangli, Kolhapur, Satara, Solapur)
c.execute(f"""
    SELECT DISTINCT
        ct.college_code, COALESCE(col.college_name, ct.college_name) AS college_name,
        ct.branch_code, ct.branch_name,
        col.region, col.district, col.college_type, col.autonomous, col.minority
    FROM cutoffs ct
    LEFT JOIN colleges col ON ct.college_code = col.college_code
    WHERE ct.stage=? AND ct.seat_type=? AND ct.branch_name IN ({ph})
      AND col.region IN ('Pune Region', 'Mumbai Region')
      AND (col.district IS NULL OR col.district NOT IN ('Solapur', 'Satara', 'Sangli', 'Kolhapur', 'Tasgaon', 'Karad', 'Miraj', 'Ichalkaranji', 'Pandharpur', 'Barshi', 'Akluj'))
    ORDER BY ct.college_code, ct.branch_name
""", [STAGE, SEAT_TYPE] + list(wanted_branches))
combos = c.fetchall()

# ── Build merged rows ─────────────────────────────────────────────────────────
rows = []
for row in combos:
    cc  = row["college_code"]; cn = row["college_name"]
    bc  = row["branch_code"];  bn = row["branch_name"]
    rg  = row["region"] or ""; di = row["district"] or ""
    ct  = row["college_type"] or "Private"
    au  = row["autonomous"] or "Non-Autonomous"
    mi  = row["minority"] or "No"

    def_o_r,  def_o_p  = get_rp(cc, bc, "DEFOPENS")
    defrsebc_r, _      = get_rp(cc, bc, "DEFRSEBC")
    defsebcs_r, _      = get_rp(cc, bc, "DEFSEBCS")

    # Skip if absolutely no DEF data at all
    if def_o_r is None and defrsebc_r is None and defsebcs_r is None:
        continue

    qs = quality_score(cc, ct, au)
    bc_best = best_chance(def_o_r, defrsebc_r, defsebcs_r)

    rows.append({
        "code":        cc,      "name":    cn,     "branch":  bn,
        "region":      rg,      "district":di,     "type":    ct,
        "autonomous":  au,      "minority":mi,
        "def_o_r":     def_o_r, "def_o_p": def_o_p,
        "defrsebc_r":  defrsebc_r,
        "defsebcs_r":  defsebcs_r,
        "quality":     qs,
        "best_chance": bc_best,
    })

conn.close()

# ── Sort: best chance first, then quality (higher = better) ──────────────────
rows.sort(key=lambda r: (r["best_chance"], -r["quality"]))

print(f"Total rows (Pune & Mumbai): {len(rows)}")
safe = sum(1 for r in rows if r["best_chance"] == 0)
mod  = sum(1 for r in rows if r["best_chance"] == 1)
reach= sum(1 for r in rows if r["best_chance"] == 2)
print(f"SAFE: {safe}  MODERATE: {mod}  REACH: {reach}")

# ─────────────────────────────────────────────────────────────────────────────
# PDF Generation
# ─────────────────────────────────────────────────────────────────────────────
PAGE  = landscape(A4)
W, H  = PAGE

# Colours
C_NAVY      = colors.HexColor("#1E3A5F")
C_SAFE_BG   = colors.HexColor("#D1FAE5")
C_SAFE_TXT  = colors.HexColor("#065F46")
C_MOD_BG    = colors.HexColor("#FEF3C7")
C_MOD_TXT   = colors.HexColor("#92400E")
C_REACH_BG  = colors.HexColor("#FEE2E2")
C_REACH_TXT = colors.HexColor("#991B1B")
C_NA_BG     = colors.HexColor("#F1F5F9")
C_HDR_BG    = colors.HexColor("#1E3A5F")
C_ALT_BG    = colors.HexColor("#F8FAFC")
C_WHITE     = colors.white
C_GOLD      = colors.HexColor("#F59E0B")
C_GREEN     = colors.HexColor("#059669")
C_RED       = colors.HexColor("#DC2626")
C_GREY      = colors.HexColor("#64748B")

CHANCE_BG  = {"SAFE": C_SAFE_BG, "MODERATE": C_MOD_BG,
              "REACH": C_REACH_BG, "N/A": C_NA_BG}
CHANCE_TXT = {"SAFE": C_SAFE_TXT, "MODERATE": C_MOD_TXT,
              "REACH": C_REACH_TXT, "N/A": C_GREY}

styles = getSampleStyleSheet()

ST_TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=16,
                           textColor=C_WHITE, alignment=TA_CENTER, spaceAfter=2)
ST_SUB   = ParagraphStyle("sub",   fontName="Helvetica",      fontSize=9,
                           textColor=C_WHITE, alignment=TA_CENTER)
ST_INFO  = ParagraphStyle("info",  fontName="Helvetica",      fontSize=9,
                           textColor=C_NAVY,  spaceAfter=2)
ST_LEG   = ParagraphStyle("leg",   fontName="Helvetica-Bold", fontSize=8,
                           textColor=C_NAVY)
ST_NOTE  = ParagraphStyle("note",  fontName="Helvetica-Oblique", fontSize=7,
                           textColor=C_GREY, alignment=TA_CENTER)

def fmt_rank(r):
    if r is None: return "—"
    return f"{r:,}"

def fmt_chance(r):
    if r is None: return "N/A"
    if r >= USER_RANK:          return "SAFE"
    if r >= USER_RANK - 8000:   return "MODERATE"
    return "REACH"

def tier_label(q):
    if q >= 180: return "★★★ Govt Premier"
    if q >= 155: return "★★★ Top Govt"
    if q >= 140: return "★★☆ Govt/Aided"
    if q >= 120: return "★★☆ Top Private"
    if q >= 100: return "★☆☆ Good Private"
    return "☆☆☆ Private"

# ── Page template ─────────────────────────────────────────────────────────────
def on_page(canvas, doc):
    canvas.saveState()
    # Header band
    canvas.setFillColor(C_NAVY)
    canvas.rect(0, H - 38*mm, W, 38*mm, fill=1, stroke=0)
    canvas.setFillColor(C_WHITE)
    canvas.setFont("Helvetica-Bold", 15)
    canvas.drawCentredString(W/2, H - 15*mm, "MHT-CET 2025-26 Defence Quota — Pune & Mumbai Colleges")
    canvas.setFont("Helvetica", 9)
    canvas.drawCentredString(W/2, H - 22*mm,
        f"Rank: {USER_RANK:,}  |  Quota: Defence (DEFOPENS / DEFRSEBC / DEFSEBCS)  |  "
        f"Branches: AI/DS/ML · CS · CE · IT · Cyber/IoT  |  Source: CAP Round I 2025-26 (Official PDF)")
    canvas.drawCentredString(W/2, H - 28*mm,
        f"Colleges in Pune & Mumbai Region only — Ranked by Quality (Best first, Worst last)")
    # Footer
    canvas.setFillColor(C_GREY)
    canvas.setFont("Helvetica", 7)
    canvas.drawCentredString(W/2, 8*mm,
        f"Page {doc.page}  |  Data: Official 2025-26 ENGG_CAP1_CutOff.pdf  |  "
        f"SAFE=cutoff≥{USER_RANK:,}  MODERATE=cutoff≥{USER_RANK-8000:,}  REACH=below  |  For reference only")
    canvas.setStrokeColor(C_NAVY)
    canvas.setLineWidth(0.5)
    canvas.line(15*mm, 13*mm, W-15*mm, 13*mm)
    canvas.restoreState()

# ── Build PDF content ─────────────────────────────────────────────────────────
os.makedirs("exports", exist_ok=True)
doc = SimpleDocTemplate(
    OUT_PATH, pagesize=PAGE,
    leftMargin=12*mm, rightMargin=12*mm,
    topMargin=42*mm, bottomMargin=18*mm,
    title="DEF Quota College List 2025-26 (Pune & Mumbai)",
    author="MHT-CET College Predictor",
)

story = []

# ── Legend card ───────────────────────────────────────────────────────────────
legend_data = [[
    Paragraph("<b>🟢 SAFE</b>", ST_LEG),
    Paragraph(f"Cutoff rank × user rank ({USER_RANK:,}) — High chance of admission", ST_INFO),
    Paragraph("<b>🟡 MODERATE</b>", ST_LEG),
    Paragraph(f"Cutoff within 8,000 of yours — Borderline ({USER_RANK-8000:,}–{USER_RANK:,})", ST_INFO),
    Paragraph("<b>🔴 REACH</b>", ST_LEG),
    Paragraph(f"Cutoff rank well below yours — Lower chance", ST_INFO),
]]
legend_table = Table(legend_data, colWidths=[28*mm, 62*mm, 30*mm, 72*mm, 22*mm, 50*mm])
legend_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#EFF6FF")),
    ("BOX",        (0,0), (-1,-1), 0.5, C_NAVY),
    ("ROWBACKGROUNDS", (0,0), (-1,-1), [colors.HexColor("#EFF6FF")]),
    ("VALIGN",     (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 4),
    ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ("LEFTPADDING", (0,0), (-1,-1), 6),
]))
story.append(legend_table)
story.append(Spacer(1, 4*mm))

# ── Summary line ──────────────────────────────────────────────────────────────
summary = (f"Total: <b>{len(rows)}</b> college-branch combinations (Pune & Mumbai)  |  "
           f"<b><font color='#059669'>{safe} SAFE</font></b>  |  "
           f"<b><font color='#D97706'>{mod} MODERATE</font></b>  |  "
           f"<b><font color='#DC2626'>{reach} REACH</font></b>  |  "
           f"Sorted by: Chance (SAFE first) then College Quality (best first)")
story.append(Paragraph(summary, ParagraphStyle("sum", fontName="Helvetica", fontSize=8.5,
                        textColor=C_NAVY, alignment=TA_CENTER, spaceAfter=4)))
story.append(HRFlowable(width="100%", thickness=1, color=C_NAVY, spaceAfter=3*mm))

# ── Table headers ─────────────────────────────────────────────────────────────
COL_W = [8*mm, 11*mm, 70*mm, 52*mm, 20*mm, 19*mm,
          22*mm, 22*mm, 22*mm]

HDR = [
    Paragraph("<b>#</b>",            ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
    Paragraph("<b>Code</b>",         ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
    Paragraph("<b>College Name</b>", ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_LEFT)),
    Paragraph("<b>Branch</b>",       ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_LEFT)),
    Paragraph("<b>Region</b>",       ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
    Paragraph("<b>Quality\nTier</b>",ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
    Paragraph("<b>DEFOPENS\nRank | Chance</b>", ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
    Paragraph("<b>DEFRSEBC\nRank | Chance</b>", ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
    Paragraph("<b>DEFSEBCS\nRank | Chance</b>", ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8, textColor=C_WHITE, alignment=TA_CENTER)),
]

table_data = [HDR]
table_cmds = [
    ("BACKGROUND",    (0,0), (-1,0),  C_HDR_BG),
    ("TEXTCOLOR",     (0,0), (-1,0),  C_WHITE),
    ("FONTNAME",      (0,0), (-1,0),  "Helvetica-Bold"),
    ("FONTSIZE",      (0,0), (-1,0),  8),
    ("ALIGN",         (0,0), (-1,0),  "CENTER"),
    ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ("GRID",          (0,0), (-1,-1), 0.3, colors.HexColor("#CBD5E1")),
    ("BOX",           (0,0), (-1,-1), 0.8, C_NAVY),
    ("TOPPADDING",    (0,0), (-1,-1), 3),
    ("BOTTOMPADDING", (0,0), (-1,-1), 3),
    ("LEFTPADDING",   (0,0), (-1,-1), 3),
    ("RIGHTPADDING",  (0,0), (-1,-1), 3),
    ("ROWBACKGROUNDS",(0,1), (-1,-1), [C_WHITE, C_ALT_BG]),
]

# ── Data rows ─────────────────────────────────────────────────────────────────
def cell_p(text, size=7.5, bold=False, color=C_NAVY, align=TA_CENTER):
    fn = "Helvetica-Bold" if bold else "Helvetica"
    return Paragraph(str(text), ParagraphStyle("c", fontName=fn, fontSize=size,
                                               textColor=color, alignment=align))

def chance_cell(rank):
    ch = fmt_chance(rank)
    bg = CHANCE_BG[ch]; tc = CHANCE_TXT[ch]
    rk = fmt_rank(rank)
    return Paragraph(f"<b>{ch}</b><br/>{rk}", ParagraphStyle("cc",
        fontName="Helvetica-Bold", fontSize=7, textColor=tc, alignment=TA_CENTER))

for i, row in enumerate(rows, 1):
    ch_def  = fmt_chance(row["def_o_r"])
    ch_rfr  = fmt_chance(row["defrsebc_r"])
    ch_sfr  = fmt_chance(row["defsebcs_r"])

    tier = tier_label(row["quality"])

    # Tier color
    if "Premier" in tier or "Top Govt" in tier:
        tier_col = colors.HexColor("#065F46")
        tier_bg  = colors.HexColor("#D1FAE5")
    elif "Govt" in tier:
        tier_col = colors.HexColor("#1D4ED8")
        tier_bg  = colors.HexColor("#DBEAFE")
    elif "Top Private" in tier:
        tier_col = colors.HexColor("#7C3AED")
        tier_bg  = colors.HexColor("#EDE9FE")
    else:
        tier_col = colors.HexColor("#78716C")
        tier_bg  = colors.HexColor("#F5F5F4")

    dr = [
        cell_p(f"<b>{i}</b>", bold=True),
        cell_p(str(row["code"])),
        cell_p(row["name"],      size=7.5, align=TA_LEFT),
        cell_p(row["branch"],    size=7.0, align=TA_LEFT),
        cell_p(row["region"].replace(" Region",""), size=7),
        Paragraph(f"<b>{tier}</b>", ParagraphStyle("t", fontName="Helvetica-Bold",
                  fontSize=6.5, textColor=tier_col, alignment=TA_CENTER)),
        chance_cell(row["def_o_r"]),
        chance_cell(row["defrsebc_r"]),
        chance_cell(row["defsebcs_r"]),
    ]
    table_data.append(dr)
    ri = i  # table row index (0=header)

    # Row-level chance colouring for overall row bg
    best = row["best_chance"]
    if best == 0:   row_bg = colors.HexColor("#F0FDF4")  # very light green
    elif best == 1: row_bg = colors.HexColor("#FFFBEB")  # very light amber
    else:           row_bg = colors.HexColor("#FFF5F5")  # very light red

    # Per-cell chance colouring
    for col_idx, ch in [(6, ch_def), (7, ch_rfr), (8, ch_sfr)]:
        if ch != "N/A":
            table_cmds.append(("BACKGROUND", (col_idx, ri), (col_idx, ri), CHANCE_BG[ch]))

    # Tier cell background
    table_cmds.append(("BACKGROUND", (5, ri), (5, ri), tier_bg))

    # Subtle row stripe (override only for non-chance cols)
    for ci in range(0, 5):
        table_cmds.append(("BACKGROUND", (ci, ri), (ci, ri), row_bg))

main_table = Table(table_data, colWidths=COL_W, repeatRows=1)
main_table.setStyle(TableStyle(table_cmds))
story.append(main_table)

story.append(Spacer(1, 6*mm))
story.append(Paragraph(
    "★ Quality Tier is based on college type (Government/Aided/Private), autonomous status, and known reputation in Maharashtra engineering education. "
    "DEFOPENS = Defence Open (all candidates with defence certificate). "
    "DEFRSEBC = Defence Reserved SEBC (district-level). "
    "DEFSEBCS = Defence SEBC State Level. "
    "All ranks are closing merit ranks from official MHT-CET 2025-26 CAP Round I cutoff list. "
    "Use this list for reference only; verify on official DTE Maharashtra portal before applying.",
    ST_NOTE))

# ── Build ─────────────────────────────────────────────────────────────────────
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print(f"\nPDF saved: {OUT_PATH}")
print(f"Total rows (Pune & Mumbai): {len(rows)}  |  SAFE: {safe}  |  MODERATE: {mod}  |  REACH: {reach}")
print("\nTop 15 (Best quality + SAFE in Pune/Mumbai):")
for i, r in enumerate(rows[:15], 1):
    ch = fmt_chance(r["def_o_r"])
    print(f"  {i:>3}. [{r['code']}] {r['name'][:40]:<40} | {r['branch'][:30]:<30} | Q={r['quality']} | DEF={r['def_o_r']} ({ch})")
