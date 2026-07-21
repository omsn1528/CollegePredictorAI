"""
2025-26 CAP Round 1 Cutoff Extractor — v2
==========================================
Fixed: ranks and percentiles are on SEPARATE lines in the PDF.

PDF structure (per branch per seat-type):
  Stage GOPENS GSCS GSTS ... GNT1S GOBCS ...      ← category header
  [S S]                                            ← optional artifact line (skip)
  I  37591 58518 94334 ...                         ← Stage I ranks (numbers only)
  (88.9550679) (82.3322294) ...                    ← percentiles in parentheses
  II 196674                                        ← Stage II ranks (SKIP)
  (8.3381964)                                      ← Stage II pcts (SKIP)

Only Stage I is imported.  Stage is stored as '2025-I'.
"""

import re
import sqlite3
import pdfplumber
from pathlib import Path

PDF_PATH = Path("pdf/2025-26 ENGG_CAP1_CutOff.pdf")
DB_PATH  = Path("database/college.db")
STAGE    = "2025-I"

# ── Seat-type header → DB value ────────────────────────────────────────────────
SEAT_TYPE_HEADERS = [
    ("State Level",
     "State Level"),
    ("Home University Seats Allotted to Home University Candidates",
     "Home University Seats Allotted to Home University Candidates"),
    ("Home University Seats Allotted to Other Than Home University Candidates",
     "Home University Seats Allotted to Other Than Home University Candidates"),
    ("Other Than Home University Seats Allotted to Other Than Home University Candidates",
     "Other Than Home University Seats Allotted to Other Than Home University Candidates"),
    ("Other Than Home University Seats Allotted to Home University Candidates",
     "Other Than Home University Seats Allotted to Home University Candidates"),
]

# ── College status → (college_type, autonomous, minority) ─────────────────────
STATUS_MAP = [
    ("Government Autonomous",          "Government Autonomous",  "Autonomous",     "No"),
    ("Government-Aided Autonomous",    "Government Aided",       "Autonomous",     "No"),
    ("Government-Aided Non-Autonomous","Government Aided",       "Non-Autonomous", "No"),
    ("Government-Aided",               "Government Aided",       "Non-Autonomous", "No"),
    ("Government Aided",               "Government Aided",       "Non-Autonomous", "No"),
    ("Minority Un-Aided",              "Private",                "Non-Autonomous", "Yes"),
    ("Un-Aided Minority",              "Private",                "Non-Autonomous", "Yes"),
    ("Aided Minority",                 "Government Aided",       "Non-Autonomous", "Yes"),
    ("Un-Aided",                       "Private",                "Non-Autonomous", "No"),
    ("Permanent Non-Granted Minority", "Private",                "Non-Autonomous", "Yes"),
    ("Permanent Non-Granted",          "Private",                "Non-Autonomous", "No"),
    ("Temporary Non-Granted Minority", "Private",                "Non-Autonomous", "Yes"),
    ("Temporary Non-Granted",          "Private",                "Non-Autonomous", "No"),
    ("University Department",          "University Department",  "Non-Autonomous", "No"),
    ("Deemed University Minority",     "Deemed University",      "Non-Autonomous", "Yes"),
    ("Deemed University",              "Deemed University",      "Non-Autonomous", "No"),
    ("Government",                     "Government",             "Non-Autonomous", "No"),
]

# ── District → region ─────────────────────────────────────────────────────────
DISTRICT_REGION = {
    "Pune": "Pune Region", "Solapur": "Pune Region", "Satara": "Pune Region",
    "Sangli": "Pune Region", "Kolhapur": "Pune Region",
    "Mumbai": "Mumbai Region", "Thane": "Mumbai Region", "Raigad": "Mumbai Region",
    "Palghar": "Mumbai Region",
    "Nashik": "Nashik Region", "Dhule": "Nashik Region", "Nandurbar": "Nashik Region",
    "Jalgaon": "Nashik Region", "Ahmednagar": "Nashik Region",
    "Nagpur": "Nagpur Region", "Wardha": "Nagpur Region", "Bhandara": "Nagpur Region",
    "Gondia": "Nagpur Region", "Chandrapur": "Nagpur Region", "Gadchiroli": "Nagpur Region",
    "Aurangabad": "CS Sambhajinagar Region", "Jalna": "CS Sambhajinagar Region",
    "Beed": "CS Sambhajinagar Region", "Osmanabad": "CS Sambhajinagar Region",
    "Latur": "CS Sambhajinagar Region", "Nanded": "CS Sambhajinagar Region",
    "Hingoli": "CS Sambhajinagar Region", "Parbhani": "CS Sambhajinagar Region",
    "Amravati": "Amravati Region", "Buldhana": "Amravati Region",
    "Akola": "Amravati Region", "Washim": "Amravati Region", "Yavatmal": "Amravati Region",
    "Ratnagiri": "Konkan Region", "Sindhudurg": "Konkan Region",
}

HU_DISTRICT = {
    "Sant Gadge Baba Amravati University":                        "Amravati",
    "Swami Ramanand Teerth Marathwada University, Nanded":        "Nanded",
    "Dr. Babasaheb Ambedkar Marathwada University, Aurangabad":   "Aurangabad",
    "Savitribai Phule Pune University":                           "Pune",
    "Mumbai University":                                          "Mumbai",
    "Shivaji University":                                         "Kolhapur",
    "Rashtrasant Tukadoji Maharaj Nagpur University":             "Nagpur",
    "North Maharashtra University":                               "Jalgaon",
    "Solapur University":                                         "Solapur",
    "Gondwana University":                                        "Gadchiroli",
    "Kavayitri Bahinabai Chaudhari North Maharashtra University": "Jalgaon",
}

# Known valid category prefixes (to filter out garbage tokens)
VALID_CAT_RE = re.compile(
    r'^(GOPENH|GOPENO|GOPENS|LOPENH|LOPENO|LOPENS|'
    r'GOBCH|GOBCO|GOBCS|LOBCH|LOBCO|LOBCS|'
    r'GSCH|GSCO|GSCS|LSCH|LSCO|LSCS|'
    r'GSTH|GSTO|GSTS|LSTH|LSTO|LSTS|'
    r'GSEBCH|GSEBCO|GSEBCS|LSEBCH|LSEBCO|LSEBCS|'
    r'GVJH|GVJO|GVJS|LVJH|LVJO|LVJS|'
    r'GNT1H|GNT1O|GNT1S|LNT1H|LNT1O|LNT1S|'
    r'GNT2H|GNT2O|GNT2S|LNT2H|LNT2O|LNT2S|'
    r'GNT3H|GNT3O|GNT3S|LNT3H|LNT3O|LNT3S|'
    r'DEFOPENS|DEFOPENH|DEFOBCS|DEFROBCS|'
    r'DEFSCS|DEFRSCS|DEFSTS|DEFRSTS|'
    r'DEFSEBCS|DEFRSEBC|DEFRSEBCS|'
    r'DEFRNT1S|DEFRNT2S|DEFRNT3S|'
    r'DEFRVJS|DEFVJS|'
    r'PWDOPENH|PWDOPENS|PWDOBCH|PWDOBCS|PWDROBC|'
    r'PWDSCH|PWDSCS|PWDRSCH|PWDRSCS|'
    r'PWDSEBCS|PWDRSEBC|'
    r'PWDRSTH|PWDRSTS|PWDRVJS|'
    r'PWDRNT1S|PWDRNT2S|PWDRNT3S|'
    r'EWS|TFWS|ORPHAN|MI|'
    r'GSEBCH|GSEBCO|GSEBCS|'
    r'AI)$'
)

# ── Helpers ────────────────────────────────────────────────────────────────────

def is_valid_cat(token: str) -> bool:
    return bool(VALID_CAT_RE.match(token))


def parse_cats_from_line(text: str) -> list[str]:
    """Extract valid category tokens from a header line."""
    tokens = text.strip().split()
    return [t for t in tokens if is_valid_cat(t)]


def parse_ranks(text: str) -> list[int]:
    """Extract integer ranks from a data line (ignore anything not a plain int)."""
    tokens = text.strip().split()
    ranks = []
    for t in tokens:
        if t.isdigit():
            ranks.append(int(t))
    return ranks


def parse_percentiles(text: str) -> list[float]:
    """Extract percentiles from a line like (88.955) (82.332) ..."""
    found = re.findall(r'\((\d+\.\d+)\)', text)
    return [float(v) for v in found]


def classify_status(status_text: str):
    if not status_text:
        return "Private", "Non-Autonomous", "No"
    for key, ct, auto, minority in STATUS_MAP:
        if key.lower() in status_text.lower():
            return ct, auto, minority
    return "Private", "Non-Autonomous", "No"


def guess_district(college_name: str, home_univ: str) -> str | None:
    d = HU_DISTRICT.get(home_univ)
    if d:
        return d
    name_l = college_name.lower()
    for dist in DISTRICT_REGION:
        if dist.lower() in name_l:
            return dist
    return None


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ── Main extraction ────────────────────────────────────────────────────────────

def extract():
    conn = get_conn()
    cur  = conn.cursor()

    # Load existing college codes
    cur.execute("SELECT college_code FROM colleges")
    existing_colleges = {r[0] for r in cur.fetchall()}
    print(f"Existing colleges in DB: {len(existing_colleges)}")

    # Clean up any previous 2025-I run
    cur.execute("DELETE FROM cutoffs WHERE stage = ?", (STAGE,))
    print(f"Cleared {cur.rowcount} previous '{STAGE}' rows")

    # Counters
    rows_ok    = 0
    colleges_seen = 0
    branches_seen = 0
    errors     = []
    new_colleges = 0

    # ── State machine ──────────────────────────────────────────────────────────
    col_code   = None   # current college code (int)
    col_name   = None   # current college name
    st_text    = None   # status text
    hu_text    = None   # home university
    br_code    = None   # current branch code
    br_name    = None   # current branch name
    seat_type  = "State Level"

    cats       = []     # categories from Stage header
    stage1_ranks = []   # ranks from "I ..." line
    skip_pct   = False  # True when we just saw "II ..." (skip its pct line)
    waiting_pct= False  # True when we have pending stage-I ranks

    # ── Patterns ──────────────────────────────────────────────────────────────
    RE_COLLEGE  = re.compile(r'^(\d{5})\s*-\s*(.+)$')
    RE_BRANCH   = re.compile(r'^(\d{10})\s*-\s*(.+)$')
    RE_STATUS   = re.compile(r'Status\s*:\s*(.+?)\s+Home University\s*:\s*(.+)', re.IGNORECASE)
    RE_STAGE_HDR= re.compile(r'^Stage\s+([A-Z0-9\s]+)$')
    RE_RANK_ROW = re.compile(r'^(I|II)\s+(\d[\d\s]*)$')
    RE_PCT_LINE = re.compile(r'^\([\d.]+\)')
    SKIP_LINES  = {
        "Government of Maharashtra",
        "State Common Entrance Test Cell",
        "Legends:",
        "Maharashtra State Seats",
    }

    print(f"Opening PDF ({PDF_PATH.stat().st_size // 1024} KB) …")

    with pdfplumber.open(PDF_PATH) as pdf:
        total = len(pdf.pages)
        print(f"Pages: {total}")

        for pidx, page in enumerate(pdf.pages):
            if pidx % 100 == 0:
                print(f"  Page {pidx+1:>5}/{total}  rows={rows_ok}")

            raw = page.extract_text()
            if not raw:
                continue

            for line in raw.split('\n'):
                line = line.strip()
                if not line:
                    continue

                # ── Skip boilerplate ───────────────────────────────────────────
                if any(s in line for s in SKIP_LINES):
                    continue
                if line.startswith("Cut Off List") or line.startswith("Degree Courses"):
                    continue
                if line in ("D", "i", "r", "D i r"):
                    continue
                # Page number
                if re.match(r'^\d+$', line) and len(line) <= 3:
                    continue

                # ── College line: DDDDD - Name ────────────────────────────────
                m = RE_COLLEGE.match(line)
                if m and len(m.group(1)) == 5:
                    col_code  = int(m.group(1))
                    col_name  = m.group(2).strip()
                    st_text   = None
                    hu_text   = None
                    seat_type = "State Level"
                    cats      = []
                    stage1_ranks = []
                    waiting_pct  = False
                    skip_pct     = False
                    colleges_seen += 1
                    continue

                # ── Branch line: DDDDDDDDDD - Name ────────────────────────────
                m = RE_BRANCH.match(line)
                if m and len(m.group(1)) == 10:
                    br_code   = m.group(1)
                    br_name   = m.group(2).strip()
                    seat_type = "State Level"
                    cats      = []
                    stage1_ranks = []
                    waiting_pct  = False
                    skip_pct     = False
                    branches_seen += 1
                    continue

                # ── Status line ────────────────────────────────────────────────
                m = RE_STATUS.search(line)
                if m:
                    st_text = m.group(1).strip()
                    hu_text = m.group(2).strip()
                    # Upsert college
                    if col_code:
                        col_type, autonomous, minority = classify_status(st_text)
                        if col_code not in existing_colleges:
                            dist   = guess_district(col_name or "", hu_text or "")
                            region = DISTRICT_REGION.get(dist) if dist else None
                            cur.execute("""
                                INSERT OR IGNORE INTO colleges
                                (college_code,college_name,district,city,
                                 home_university,college_type,autonomous,
                                 minority,status,region)
                                VALUES(?,?,?,?,?,?,?,?,?,?)
                            """, (col_code, col_name, dist, dist,
                                  hu_text, col_type, autonomous,
                                  minority, st_text, region))
                            existing_colleges.add(col_code)
                            new_colleges += 1
                        else:
                            cur.execute("""
                                UPDATE colleges SET
                                    college_name=?, home_university=?,
                                    college_type=?, autonomous=?, minority=?
                                WHERE college_code=?
                            """, (col_name, hu_text, col_type,
                                  autonomous, minority, col_code))
                    continue

                # ── Seat-type header ───────────────────────────────────────────
                matched_st = None
                for hdr, val in SEAT_TYPE_HEADERS:
                    if line.startswith(hdr):
                        matched_st = val
                        break
                if matched_st:
                    seat_type = matched_st
                    cats = []
                    stage1_ranks = []
                    waiting_pct  = False
                    skip_pct     = False
                    continue

                # ── Stage category header: "Stage CAT1 CAT2 ..." ──────────────
                if line.startswith("Stage "):
                    raw_cats = line[6:].strip()
                    new_cats = parse_cats_from_line(raw_cats)
                    if new_cats:
                        cats = new_cats
                        stage1_ranks = []
                        waiting_pct  = False
                        skip_pct     = False
                    continue

                # ── Rank data row: "I <nums>" or "II <nums>" ──────────────────
                if line.startswith('I ') or line == 'I':
                    # Stage I ranks
                    nums = parse_ranks(line[2:] if len(line) > 2 else "")
                    if nums:
                        stage1_ranks = nums
                        waiting_pct  = True
                        skip_pct     = False
                    continue

                if line.startswith('II ') or line == 'II':
                    # Stage II — skip this and its following pct line
                    stage1_ranks = []
                    waiting_pct  = True
                    skip_pct     = True
                    continue

                # ── Percentile line: "(88.95) (82.33) ..." ────────────────────
                if RE_PCT_LINE.match(line):
                    pcts = parse_percentiles(line)

                    if skip_pct or not waiting_pct:
                        # Stage II or no pending ranks — discard
                        waiting_pct = False
                        skip_pct    = False
                        continue

                    # Pair with pending stage I ranks
                    if not cats or not stage1_ranks:
                        waiting_pct = False
                        continue

                    pairs = min(len(cats), len(stage1_ranks), len(pcts))
                    if pairs == 0:
                        waiting_pct = False
                        continue

                    if not col_code or not br_code:
                        waiting_pct = False
                        continue

                    for i in range(pairs):
                        try:
                            cur.execute("""
                                INSERT INTO cutoffs
                                    (stage,category,rank,percentile,
                                     college_code,college_name,status,
                                     branch_code,branch_name,seat_type)
                                VALUES(?,?,?,?,?,?,?,?,?,?)
                            """, (
                                STAGE, cats[i], stage1_ranks[i], pcts[i],
                                col_code, col_name, st_text,
                                br_code, br_name, seat_type,
                            ))
                            rows_ok += 1
                        except Exception as e:
                            errors.append(f"p{pidx+1}: {e}")

                    waiting_pct  = False
                    stage1_ranks = []
                    continue

    conn.commit()
    conn.close()

    print(f"\n{'='*65}")
    print(f"  EXTRACTION COMPLETE  ({STAGE})")
    print(f"{'='*65}")
    print(f"  Pages          : {total}")
    print(f"  Colleges seen  : {colleges_seen}")
    print(f"  Branches seen  : {branches_seen}")
    print(f"  Rows inserted  : {rows_ok}")
    print(f"  New colleges   : {new_colleges}")
    print(f"  Errors         : {len(errors)}")
    if errors[:15]:
        for e in errors[:15]:
            print(f"    {e}")


if __name__ == "__main__":
    extract()
