import sqlite3
import sys
sys.path.insert(0, ".")
from api.branch_groups import BRANCH_GROUPS

USER_PCT = 55.6712077
USER_RANK = 158601

# Find Mechanical and related branches
mech_branches = BRANCH_GROUPS["Mechanical Engineering"] + [
    "Automobile Engineering",
    "Production Engineering",
    "Production Engineering[Sandwich]",
    "Manufacturing Science and Engineering",
    "Mechatronics Engineering",
    "Robotics and Automation",
    "Automation and Robotics",
]

# Prestige scores for colleges (reputation weight)
PRESTIGE = {
    3003: 100, # COEP Pune
    3001: 100, # VJTI Mumbai
    6023: 95,  # Walchand Sangli
    6006: 90,  # COEP (sometimes listed as 6006 or 3003)
    6276: 85,  # MIT Kothrud Pune
    6252: 85,  # PICT Pune
    2020: 85,  # SGGS Nanded
    6007: 85,  # Government College of Engineering, Karad
    6036: 82,  # Government College of Engineering, Kolhapur
    4001: 82,  # Government College of Engineering, Aurangabad
    1002: 80,  # Government College of Engineering, Amravati
    1004: 80,  # Government College of Engineering, Nagpur
    5004: 78,  # Government College of Engineering, Jalgaon
    3012: 75,  # VJTI
    6250: 75,  # DY Patil Akurdi Pune
    6278: 72,  # VIT Pune
    6284: 70,  # Vidya Pratishthan Baramati
    6175: 68,  # Pimpri Chinchwad College of Engineering (PCCOE)
    6184: 65,  # Trinity College Pune
    6187: 65,  # Sinhgad Academy Kondhwa
    6283: 65,  # Annasaheb Dange Ashta
    6156: 62,  # MMCOE Pune
    6298: 60,  # Zeal Pune
    6222: 60,  # DY Patil Kolhapur
    5330: 58,  # PVG Pune
    1101: 58,  # SSGMCE Shegaon
}

TYPE_SCORE = {
    "Government Autonomous": 90,
    "Government": 85,
    "University Department": 80,
    "Government Aided": 75,
    "Private Autonomous": 65,
    "Private": 50,
}

conn = sqlite3.connect("database/college.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

placeholders = ",".join("?" * len(mech_branches))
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
      AND ct.branch_name IN ({placeholders})
""", list(mech_branches))

rows = c.fetchall()

results = []
for r in rows:
    cc = r["college_code"]
    bc = r["branch_code"]
    cname = r["college_name"]
    bname = r["branch_name"]
    ctype = r["college_type"] or "Private"
    auto = r["autonomous"] or "Non-Autonomous"
    district = r["district"] or "Unknown"
    region = r["region"] or "Unknown"
    
    # Get SEBC cutoff info
    c.execute("""
        SELECT category, rank, percentile, seat_type FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_code=?
          AND category IN ('GSEBCH', 'GSEBCS', 'GSEBCO')
        ORDER BY percentile DESC
    """, (cc, bc))
    sebc_seats = c.fetchall()
    
    # Get Defence cutoff info
    c.execute("""
        SELECT category, rank, percentile, seat_type FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_code=?
          AND category IN ('DEFOPENS', 'DEFSEBCS', 'DEFRSEBC', 'DEFRSEBCS')
        ORDER BY percentile DESC
    """, (cc, bc))
    def_seats = c.fetchall()
    
    # Determine best SEBC and DEF cutoff values
    best_sebc_pct = None
    best_sebc_rank = None
    best_sebc_cat = None
    for s in sebc_seats:
        if best_sebc_pct is None or s["percentile"] < best_sebc_pct:
            best_sebc_pct = s["percentile"]
            best_sebc_rank = s["rank"]
            best_sebc_cat = s["category"]
            
    best_def_pct = None
    best_def_rank = None
    best_def_cat = None
    for d in def_seats:
        if best_def_pct is None or d["percentile"] < best_def_pct:
            best_def_pct = d["percentile"]
            best_def_rank = d["rank"]
            best_def_cat = d["category"]

    # Calculate prestige and quality score
    t_score = TYPE_SCORE.get(ctype, 40)
    if auto == "Autonomous":
        t_score += 10
    p_score = PRESTIGE.get(cc, 0)
    q_score = t_score + p_score
    
    # Determine chance category based on best SEBC cutoff (since Defence is No)
    # If no SEBC seats found, we fall back to general open/state seats or look at DEF
    cutoff_val = best_sebc_pct if best_sebc_pct is not None else (best_def_pct if best_def_pct is not None else 999)
    cutoff_rank = best_sebc_rank if best_sebc_rank is not None else (best_def_rank if best_def_rank is not None else 999999)
    
    if cutoff_val == 999:
        chance_str = "Unknown"
        category = "Reach"
    elif cutoff_val > USER_PCT + 12: # Cutoff is significantly higher than candidate's score
        chance_str = "Low"
        category = "Dream"
    elif cutoff_val > USER_PCT: # Cutoff is slightly higher than candidate's score
        chance_str = "Moderate"
        category = "Reach"
    elif cutoff_val > USER_PCT - 10: # Cutoff is slightly below candidate's score
        chance_str = "High"
        category = "Moderate"
    else: # Cutoff is significantly below candidate's score
        chance_str = "Very High"
        category = "Safe"
        
    results.append({
        "code": cc,
        "name": cname,
        "branch": bname,
        "district": district,
        "region": region,
        "type": ctype,
        "autonomous": auto,
        "sebc_pct": best_sebc_pct,
        "sebc_rank": best_sebc_rank,
        "sebc_cat": best_sebc_cat,
        "def_pct": best_def_pct,
        "def_rank": best_def_rank,
        "def_cat": best_def_cat,
        "q_score": q_score,
        "chance": chance_str,
        "category": category
    })

# Sort all by quality score first, then cutoff closeness
results.sort(key=lambda x: (-x["q_score"], x["sebc_pct"] if x["sebc_pct"] is not None else 999))

print(f"Total options: {len(results)}")
categories = {"Dream": [], "Reach": [], "Moderate": [], "Safe": []}
for r in results:
    if r["category"] in categories:
        categories[r["category"]].append(r)

print(f"Dream: {len(categories['Dream'])}")
print(f"Reach: {len(categories['Reach'])}")
print(f"Moderate: {len(categories['Moderate'])}")
print(f"Safe: {len(categories['Safe'])}")

# Output the categories for counselor list
for cat_name in ["Dream", "Reach", "Moderate", "Safe"]:
    print(f"\n=== {cat_name.upper()} ===")
    for item in categories[cat_name][:15]:
        cutoff_str = f"{item['sebc_pct']:.4f}%" if item['sebc_pct'] is not None else "N/A"
        print(f"  [{item['code']}] {item['name'][:40]:<40} | {item['branch'][:30]:<30} | Cutoff={cutoff_str:<10} | Q={item['q_score']} | Chance={item['chance']}")

conn.close()
