"""
Post-extraction validation for 2025-I data.
Run after extract_2025_cap1.py completes.

Checks:
1. Total row count
2. Category distribution
3. Unmapped branches (not in branch_groups.py)
4. College count
5. Random spot-check against PDF (a few known values)
6. Percentile range sanity (0-100)
7. Rank range sanity (> 0)
"""
import sqlite3
import sys
sys.path.insert(0, '.')
from api.branch_groups import BRANCH_GROUPS

DB_PATH = "database/college.db"
STAGE   = "2025-I"

def main():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    print("=" * 65)
    print(f"  VALIDATION REPORT: stage={STAGE}")
    print("=" * 65)

    # 1. Total rows
    c.execute("SELECT COUNT(*) FROM cutoffs WHERE stage=?", (STAGE,))
    total = c.fetchone()[0]
    print(f"\n1. Total rows          : {total:,}")

    # 2. Category distribution (top 30)
    c.execute("""
        SELECT category, COUNT(*) cnt FROM cutoffs WHERE stage=?
        GROUP BY category ORDER BY cnt DESC
    """, (STAGE,))
    rows = c.fetchall()
    print(f"\n2. Categories found    : {len(rows)}")
    print("   Top 15:")
    for r in rows[:15]:
        print(f"   {r['category']:<20} {r['cnt']:>5} rows")

    # 3. Seat type distribution
    c.execute("""
        SELECT seat_type, COUNT(*) cnt FROM cutoffs WHERE stage=?
        GROUP BY seat_type ORDER BY cnt DESC
    """, (STAGE,))
    print(f"\n3. Seat types:")
    for r in c.fetchall():
        print(f"   {r['seat_type'][:60]:<60} {r['cnt']:>5}")

    # 4. College count
    c.execute("SELECT COUNT(DISTINCT college_code) FROM cutoffs WHERE stage=?", (STAGE,))
    clg_count = c.fetchone()[0]
    print(f"\n4. Distinct colleges   : {clg_count}")

    # 5. Branch count + unmapped branches
    c.execute("SELECT DISTINCT branch_name FROM cutoffs WHERE stage=?", (STAGE,))
    all_branches = {r[0] for r in c.fetchall()}
    all_mapped   = set()
    for branches in BRANCH_GROUPS.values():
        all_mapped.update(branches)
    unmapped = sorted(all_branches - all_mapped)
    print(f"\n5. Distinct branches   : {len(all_branches)}")
    print(f"   Mapped branches     : {len(all_branches) - len(unmapped)}")
    print(f"   Unmapped branches   : {len(unmapped)}")
    if unmapped:
        print("   Unmapped list:")
        for b in unmapped[:30]:
            print(f"     - {b}")

    # 6. Sanity checks
    c.execute("SELECT MIN(percentile), MAX(percentile) FROM cutoffs WHERE stage=?", (STAGE,))
    pmin, pmax = c.fetchone()
    c.execute("SELECT MIN(rank), MAX(rank) FROM cutoffs WHERE stage=?", (STAGE,))
    rmin, rmax = c.fetchone()
    print(f"\n6. Percentile range    : {pmin:.4f} – {pmax:.4f}")
    print(f"   Rank range         : {rmin:,} – {rmax:,}")

    # Bad percentiles
    c.execute("SELECT COUNT(*) FROM cutoffs WHERE stage=? AND (percentile < 0 OR percentile > 100)", (STAGE,))
    bad_pct = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM cutoffs WHERE stage=? AND rank <= 0", (STAGE,))
    bad_rank = c.fetchone()[0]
    print(f"   Bad percentiles    : {bad_pct}")
    print(f"   Bad ranks          : {bad_rank}")

    # 7. Spot-check known values from PDF (page 1: 01002, branch 0100219110, Civil Engg)
    print(f"\n7. Spot-check (01002 Civil Engg, GOPENS):")
    c.execute("""
        SELECT category, rank, percentile FROM cutoffs
        WHERE stage=? AND college_code=1002 AND branch_code='0100219110'
          AND category='GOPENS'
    """, (STAGE,))
    row = c.fetchone()
    if row:
        print(f"   GOPENS: rank={row['rank']}  pct={row['percentile']:.7f}")
        print(f"   PDF expected: rank=37591  pct=88.9550679")
        ok = row['rank'] == 37591 and abs(row['percentile'] - 88.9550679) < 0.001
        print(f"   MATCH: {'✅ YES' if ok else '❌ NO'}")
    else:
        print("   ❌ Row not found!")

    print(f"\n8. Spot-check (01002 Civil Engg, EWS):")
    c.execute("""
        SELECT category, rank, percentile FROM cutoffs
        WHERE stage=? AND college_code=1002 AND branch_code='0100219110'
          AND category='EWS'
    """, (STAGE,))
    row = c.fetchone()
    if row:
        print(f"   EWS: rank={row['rank']}  pct={row['percentile']:.7f}")
        print(f"   PDF expected: rank=90389  pct=71.4755245")
        ok = row['rank'] == 90389 and abs(row['percentile'] - 71.4755245) < 0.001
        print(f"   MATCH: {'✅ YES' if ok else '❌ NO'}")
    else:
        print("   ❌ Row not found!")

    # 9. Comparison with existing data
    c.execute("SELECT stage, COUNT(*) cnt FROM cutoffs GROUP BY stage ORDER BY stage")
    print(f"\n9. All stages in DB:")
    for r in c.fetchall():
        print(f"   stage={r['stage']:<10} {r['cnt']:>7,} rows")

    conn.close()
    print("\n" + "=" * 65)

if __name__ == "__main__":
    main()
