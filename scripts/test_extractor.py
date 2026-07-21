"""Quick sanity test: run extractor logic on first 15 pages and print results."""
import re
import pdfplumber
from pathlib import Path

PDF_PATH = Path("pdf/2025-26 ENGG_CAP1_CutOff.pdf")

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
    r'EWS|TFWS|ORPHAN|MI|AI)$'
)

SEAT_TYPE_HEADERS = [
    ("State Level", "State Level"),
    ("Home University Seats Allotted to Home University Candidates",
     "Home University Seats Allotted to Home University Candidates"),
    ("Home University Seats Allotted to Other Than Home University Candidates",
     "Home University Seats Allotted to Other Than Home University Candidates"),
    ("Other Than Home University Seats Allotted to Other Than Home University Candidates",
     "Other Than Home University Seats Allotted to Other Than Home University Candidates"),
    ("Other Than Home University Seats Allotted to Home University Candidates",
     "Other Than Home University Seats Allotted to Home University Candidates"),
]

def parse_cats(text):
    return [t for t in text.strip().split() if VALID_CAT_RE.match(t)]

def parse_ranks(text):
    return [int(t) for t in text.strip().split() if t.isdigit()]

def parse_pcts(text):
    return [float(v) for v in re.findall(r'\((\d+\.\d+)\)', text)]

RE_COLLEGE  = re.compile(r'^(\d{5})\s*-\s*(.+)$')
RE_BRANCH   = re.compile(r'^(\d{10})\s*-\s*(.+)$')
RE_PCT_LINE = re.compile(r'^\([\d.]+\)')
SKIP_LINES  = {"Government of Maharashtra", "State Common Entrance Test Cell",
               "Legends:", "Maharashtra State Seats"}

col_code = None; col_name = None; br_code = None; br_name = None
seat_type = "State Level"; cats = []; stage1_ranks = []
waiting_pct = False; skip_pct = False
total_rows = 0

print("Testing first 15 pages...\n")

with pdfplumber.open(PDF_PATH) as pdf:
    for pidx in range(15):
        page = pdf.pages[pidx]
        raw = page.extract_text()
        if not raw:
            continue
        print(f"=== PAGE {pidx+1} ===")
        for line in raw.split('\n'):
            line = line.strip()
            if not line: continue
            if any(s in line for s in SKIP_LINES): continue
            if line.startswith("Cut Off List") or line.startswith("Degree Courses"): continue

            m = RE_COLLEGE.match(line)
            if m and len(m.group(1)) == 5:
                col_code = int(m.group(1)); col_name = m.group(2).strip()
                cats = []; stage1_ranks = []; waiting_pct = False; skip_pct = False
                continue

            m = RE_BRANCH.match(line)
            if m and len(m.group(1)) == 10:
                br_code = m.group(1); br_name = m.group(2).strip()
                seat_type = "State Level"; cats = []; stage1_ranks = []
                waiting_pct = False; skip_pct = False
                continue

            matched_st = None
            for hdr, val in SEAT_TYPE_HEADERS:
                if line.startswith(hdr):
                    matched_st = val; break
            if matched_st:
                seat_type = matched_st; cats = []; continue

            if line.startswith("Stage "):
                raw_cats = line[6:].strip()
                new_cats = parse_cats(raw_cats)
                if new_cats:
                    cats = new_cats; stage1_ranks = []; waiting_pct = False; skip_pct = False
                    print(f"  CATS({len(cats)}): {cats[:5]}...")
                continue

            if line.startswith('I ') or line == 'I':
                nums = parse_ranks(line[2:] if len(line) > 2 else "")
                if nums:
                    stage1_ranks = nums; waiting_pct = True; skip_pct = False
                    print(f"  RANKS({len(nums)}): {nums[:5]}...")
                continue

            if line.startswith('II ') or line == 'II':
                stage1_ranks = []; waiting_pct = True; skip_pct = True
                continue

            if RE_PCT_LINE.match(line):
                pcts = parse_pcts(line)
                if skip_pct or not waiting_pct:
                    waiting_pct = False; skip_pct = False; continue
                if not cats or not stage1_ranks: waiting_pct = False; continue
                pairs = min(len(cats), len(stage1_ranks), len(pcts))
                if pairs > 0 and col_code and br_code:
                    print(f"  MATCH: {br_name[:35]:<35} | {cats[0]}: rank={stage1_ranks[0]} pct={pcts[0]:.4f}  [{pairs} pairs]")
                    total_rows += pairs
                waiting_pct = False; stage1_ranks = []

print(f"\n{'='*60}")
print(f"Total data points found in first 15 pages: {total_rows}")
