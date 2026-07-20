import sqlite3

conn = sqlite3.connect('database/college.db')
c = conn.cursor()

c.execute("SELECT DISTINCT category FROM cutoffs WHERE category LIKE '%SEBC%' ORDER BY category")
print('SEBC categories:', [r[0] for r in c.fetchall()])

c.execute("SELECT COUNT(*) FROM colleges WHERE region='Pune Region'")
print('Pune region colleges:', c.fetchone()[0])

c.execute("""SELECT DISTINCT branch_name FROM cutoffs 
WHERE branch_name LIKE '%Mechanical%' 
   OR branch_name LIKE '%Mechatro%' 
   OR branch_name LIKE '%Automobile%' 
   OR branch_name LIKE '%Production%' 
   OR branch_name LIKE '%Manufacturing%'
ORDER BY branch_name""")
print('Mechanical-related branches:')
for r in c.fetchall():
    print(' ', r[0])

conn.close()
