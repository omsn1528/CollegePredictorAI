import sqlite3, sys
sys.path.insert(0, '.')
from api.branch_groups import BRANCH_GROUPS

conn = sqlite3.connect('database/college.db')
c = conn.cursor()
c.execute("SELECT DISTINCT branch_name FROM cutoffs WHERE stage='2025-I'")
all_branches = {r[0] for r in c.fetchall()}
all_mapped = set()
for branches in BRANCH_GROUPS.values():
    all_mapped.update(branches)
unmapped = sorted(all_branches - all_mapped)
print(f'Total 2025-I branches: {len(all_branches)}')
print(f'Unmapped after fix: {len(unmapped)}')
if unmapped:
    for b in unmapped:
        print(f'  STILL UNMAPPED: {b}')
else:
    print('ALL BRANCHES MAPPED!')

# Spot-check CSE at Govt College Amravati (01002)
c.execute("SELECT rank, percentile FROM cutoffs WHERE stage='2025-I' AND college_code=1002 AND branch_code='0100224210' AND category='GOPENS'")
row = c.fetchone()
if row:
    print(f'CSE GOPENS: rank={row[0]} pct={row[1]:.7f}  (PDF expected: 9196 / 97.3737374)')
    print(f'MATCH: {"YES" if row[0]==9196 else "NO - MISMATCH!"}')

# Stage counts
c.execute("SELECT stage, COUNT(*) cnt FROM cutoffs GROUP BY stage ORDER BY stage")
print('\nAll stage counts:')
for r in c.fetchall():
    print(f'  stage={r[0]:<10} {r[1]:>7,} rows')
conn.close()
