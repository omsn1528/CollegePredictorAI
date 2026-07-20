import sqlite3
conn = sqlite3.connect('database/college.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Find wadia / modern colleges
c.execute("""SELECT col.college_code, col.college_name, col.region, col.district, col.college_type
              FROM colleges col
              WHERE col.college_name LIKE '%wadia%' OR col.college_name LIKE '%modern%'
              ORDER BY col.college_name""")
cols = c.fetchall()
print('=== Matching colleges ===')
for r in cols:
    print(f'  [{r["college_code"]}] {r["college_name"]}')
    print(f'       Region: {r["region"]}  District: {r["district"]}  Type: {r["college_type"]}')

# Now check their mech cutoffs in both rounds for SEBC
print()
print('=== Mech cutoffs for SEBC (both rounds) ===')
codes = [str(r['college_code']) for r in cols]
if codes:
    ph = ','.join('?' for _ in codes)
    c.execute(f"""
        SELECT ct.stage, ct.college_code, ct.college_name, ct.branch_name,
               ct.category, ct.rank, ct.percentile
        FROM cutoffs ct
        WHERE ct.college_code IN ({ph})
          AND ct.category IN ('GSEBCH','GSEBCS','GSEBCO')
          AND (ct.branch_name LIKE '%Mechanical%' OR ct.branch_name LIKE '%Mechatro%'
               OR ct.branch_name LIKE '%Automobile%' OR ct.branch_name LIKE '%Production%')
        ORDER BY ct.college_code, ct.stage, ct.percentile DESC
    """, codes)
    rows = c.fetchall()
    if rows:
        for r in rows:
            print(f'  Round {r["stage"]} | {r["college_name"][:30]}... | {r["branch_name"]} | {r["category"]} | Cutoff: {r["percentile"]}% | Rank: {r["rank"]}')
    else:
        print('  No SEBC Mech cutoffs found for these colleges')
        # Check ALL categories for these colleges + mech
        print()
        print('=== ALL categories mech cutoffs ===')
        c.execute(f"""
            SELECT ct.stage, ct.college_name, ct.branch_name, ct.category, ct.rank, ct.percentile
            FROM cutoffs ct
            WHERE ct.college_code IN ({ph})
              AND (ct.branch_name LIKE '%Mechanical%' OR ct.branch_name LIKE '%Mechatro%')
            ORDER BY ct.stage, ct.category, ct.percentile DESC
        """, codes)
        for r in c.fetchall():
            print(f'  Round {r["stage"]} | {r["college_name"][:30]}... | {r["branch_name"]} | {r["category"]} | {r["percentile"]}% | Rank {r["rank"]}')

conn.close()
