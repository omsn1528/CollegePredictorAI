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

conn = sqlite3.connect("database/college.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Query all cutoffs for stage 2025-I (latest) for these branches
# We want to check SEBC (GSEBCH, GSEBCS, GSEBCO) and DEF (DEFOPENS, DEFSEBCS, DEFRSEBCS, DEFRSEBC) cutoffs.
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
print(f"Found {len(rows)} matching college-branch combinations.")

# We will collect the cutoff ranks and percentiles for each college-branch combo
results = []
for r in rows:
    cc = r["college_code"]
    bc = r["branch_code"]
    
    # Query SEBC cutoffs
    # MHT-CET has GSEBCH (Home University), GSEBCO (Other than Home University), GSEBCS (State Level)
    sebc_cutoffs = []
    c.execute("""
        SELECT category, rank, percentile, seat_type FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_code=?
          AND category IN ('GSEBCH', 'GSEBCS', 'GSEBCO')
    """, (cc, bc))
    for sc in c.fetchall():
        sebc_cutoffs.append(dict(sc))
        
    # Query DEF cutoffs
    def_cutoffs = []
    c.execute("""
        SELECT category, rank, percentile, seat_type FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_code=?
          AND category IN ('DEFOPENS', 'DEFSEBCS', 'DEFRSEBC', 'DEFRSEBCS')
    """, (cc, bc))
    for dc in c.fetchall():
        def_cutoffs.append(dict(dc))
        
    results.append({
        "code": cc,
        "name": r["college_name"],
        "branch_code": bc,
        "branch": r["branch_name"],
        "region": r["region"],
        "district": r["district"],
        "type": r["college_type"],
        "autonomous": r["autonomous"],
        "hu": r["home_university"],
        "sebc": sebc_cutoffs,
        "def": def_cutoffs
    })

print(f"Processed {len(results)} results.")

# Let's inspect a few top colleges to see if we have their cutoffs
for r in results[:10]:
    if r["sebc"] or r["def"]:
        print(f"\n{r['name']} ({r['code']}) - {r['branch']}")
        print("  SEBC:", [(s["category"], s["rank"], s["percentile"]) for s in r["sebc"]])
        print("  DEF:", [(d["category"], d["rank"], d["percentile"]) for d in r["def"]])

conn.close()
