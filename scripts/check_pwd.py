import sqlite3
conn = sqlite3.connect('database/college.db')
c = conn.cursor()
c.execute("SELECT DISTINCT category FROM cutoffs WHERE category LIKE 'PWD%' ORDER BY category")
print('PWD categories:', [r[0] for r in c.fetchall()])
conn.close()
