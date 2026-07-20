import sqlite3
conn = sqlite3.connect('database/college.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# Check what regions exist in colleges table
c.execute('SELECT DISTINCT region FROM colleges ORDER BY region')
regions = [r[0] for r in c.fetchall()]
print('Regions in colleges table:')
for r in regions:
    print(f'  [{r}]')

# Check how many colleges have region set
c.execute("SELECT COUNT(*) FROM colleges WHERE region IS NULL OR region = ''")
empty = c.fetchone()[0]
c.execute('SELECT COUNT(*) FROM colleges')
total = c.fetchone()[0]
print(f'\nColleges with empty region: {empty}/{total}')

# Show sample of college + region
c.execute("SELECT college_code, college_name, region, district FROM colleges LIMIT 10")
print('\nSample colleges:')
for row in c.fetchall():
    print(f'  {row["college_code"]} | {row["college_name"][:40]} | region=[{row["region"]}] district=[{row["district"]}]')

conn.close()
