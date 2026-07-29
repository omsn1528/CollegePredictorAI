import sqlite3

conn = sqlite3.connect('database/college.db')
c = conn.cursor()

TARGET_PCT = 83.7030299

# Find closest percentile matches in 2025-I data for key categories
categories = {
    'General Open (GOPENS)':   'GOPENS',
    'General SEBC (GSEBCS)':   'GSEBCS',
    'Defence Open (DEFOPENS)': 'DEFOPENS',
    'Defence SEBC (DEFSEBCS)': 'DEFSEBCS',
    'DEF+SEBC Res (DEFRSEBC)': 'DEFRSEBC',
    'Ladies Open (LOPENS)':    'LOPENS',
    'EWS':                     'EWS',
}

print(f"Percentile: {TARGET_PCT}")
print(f"Data source: 2025-26 CAP Round I (State Level seats)\n")
print(f"{'Category':<30} {'Rank Below':<15} {'Rank Above':<15} {'Est. Rank':<15}")
print("-"*75)

for label, cat in categories.items():
    # Find the closest rank just below percentile
    c.execute("""
        SELECT rank, percentile FROM cutoffs
        WHERE stage='2025-I' AND category=? AND seat_type='State Level'
          AND percentile <= ?
        ORDER BY percentile DESC
        LIMIT 1
    """, (cat, TARGET_PCT))
    below = c.fetchone()

    # Find closest rank just above percentile
    c.execute("""
        SELECT rank, percentile FROM cutoffs
        WHERE stage='2025-I' AND category=? AND seat_type='State Level'
          AND percentile >= ?
        ORDER BY percentile ASC
        LIMIT 1
    """, (cat, TARGET_PCT))
    above = c.fetchone()

    if below and above:
        # Interpolate
        pct_range = above[1] - below[1]
        if pct_range > 0:
            ratio = (TARGET_PCT - below[1]) / pct_range
            est_rank = int(below[0] + ratio * (above[0] - below[0]))
        else:
            est_rank = below[0]
        print(f"{label:<30} {below[0]:<15,} {above[0]:<15,} ~{est_rank:<14,}")
    elif below:
        print(f"{label:<30} {below[0]:<15,} {'N/A':<15} ~{below[0]:<14,}")
    elif above:
        print(f"{label:<30} {'N/A':<15} {above[0]:<15,} ~{above[0]:<14,}")
    else:
        print(f"{label:<30} No data for this category")

print("\n--- Detailed context: State-Level GOPENS around pct=83.70 ---")
c.execute("""
    SELECT rank, percentile, college_name, branch_name FROM cutoffs
    WHERE stage='2025-I' AND category='GOPENS' AND seat_type='State Level'
      AND percentile BETWEEN 83.0 AND 84.5
    ORDER BY percentile DESC
    LIMIT 15
""")
rows = c.fetchall()
for r in rows:
    marker = " <<<< YOU" if abs(r[1] - TARGET_PCT) < 0.15 else ""
    print(f"  rank={r[0]:>7,}  pct={r[1]:.7f}  {r[2][:35]:<35} {r[3][:30]}{marker}")

conn.close()
