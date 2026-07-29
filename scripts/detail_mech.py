import sqlite3

conn = sqlite3.connect("database/college.db")
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Find specific details for colleges in Pune and Mumbai Region
c.execute("""
    SELECT DISTINCT
        ct.college_code,
        col.college_name,
        ct.branch_name,
        col.region,
        col.district,
        col.college_type,
        col.autonomous,
        col.home_university
    FROM cutoffs ct
    JOIN colleges col ON ct.college_code = col.college_code
    WHERE ct.stage='2025-I'
      AND col.region IN ('Pune Region', 'Mumbai Region')
      AND (ct.branch_name LIKE '%Mechanical%' OR ct.branch_name LIKE '%Mechatronics%' OR ct.branch_name LIKE '%Automobile%' OR ct.branch_name LIKE '%Production%' OR ct.branch_name LIKE '%Robotics%')
""")

rows = c.fetchall()
print(f"Found {len(rows)} matching options.")

# Fetch cutoffs for each
results = []
for r in rows:
    cc = r["college_code"]
    bc = r["branch_name"]
    
    # Get SEBC cutoff
    c.execute("""
        SELECT category, rank, percentile FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_name=?
          AND category IN ('GSEBCH', 'GSEBCS', 'GSEBCO')
    """, (cc, bc))
    sebc = c.fetchall()
    
    # Get DEF cutoff
    c.execute("""
        SELECT category, rank, percentile FROM cutoffs
        WHERE stage='2025-I' AND college_code=? AND branch_name=?
          AND category IN ('DEFOPENS', 'DEFSEBCS', 'DEFRSEBC')
    """, (cc, bc))
    deft = c.fetchall()
    
    sebc_str = ", ".join([f"{s[0]}:{s[2]:.2f}%" for s in sebc])
    def_str = ", ".join([f"{d[0]}:{d[2]:.2f}%" for d in deft])
    
    results.append({
        "code": cc,
        "name": r["college_name"],
        "branch": bc,
        "district": r["district"],
        "type": r["college_type"],
        "auto": r["autonomous"],
        "sebc": sebc_str or "N/A",
        "def": def_str or "N/A",
        "sebc_pct": sebc[0][2] if sebc else None
    })

# Sort by sebc_pct
results.sort(key=lambda x: x["sebc_pct"] if x["sebc_pct"] is not None else 999)

for r in results[:40]:
    print(f"[{r['code']}] {r['name'][:40]:<40} | {r['branch'][:30]:<30} | SEBC: {r['sebc']} | DEF: {r['def']}")

conn.close()
