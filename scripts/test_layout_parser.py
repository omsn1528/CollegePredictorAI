import re

header = "     Stage GOPENS  GSCS   GSTS   GOBCS LOPENS  LSTS   LNT3S  LSEBCS PWDOPENS TFWS ORPHAN  EWS"
rank   = "      II                                     75967"
pct    = "                                             (72.775)"

# Find start and end indices of all words in header (excluding 'Stage')
def get_centers(line):
    words = []
    for m in re.finditer(r'\S+', line):
        words.append({
            "text": m.group(0),
            "center": (m.start() + m.end()) / 2
        })
    return words

header_words = get_centers(header)
rank_words = get_centers(rank)
pct_words = get_centers(pct)

# Exclude 'Stage' from header
categories = [w for w in header_words if w['text'] != 'Stage']
# Exclude 'II' from rank
ranks = [w for w in rank_words if w['text'] not in ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII']]

for r in ranks:
    # Find closest category
    closest_cat = min(categories, key=lambda c: abs(c['center'] - r['center']))
    
    # Find closest percentile if any
    closest_pct = None
    if pct_words:
        closest_pct = min(pct_words, key=lambda p: abs(p['center'] - r['center']))
        # Must be reasonably close
        if abs(closest_pct['center'] - r['center']) > 15:
            closest_pct = None
            
    pct_val = closest_pct['text'] if closest_pct else ""
    print(f"[{closest_cat['text']}] -> Rank: {r['text']}, Pct: {pct_val}")
