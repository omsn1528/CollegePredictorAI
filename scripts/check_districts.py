import sqlite3
conn = sqlite3.connect('database/college.db')
c = conn.cursor()
c.execute('SELECT DISTINCT district, region FROM colleges ORDER BY region')
for row in c.fetchall():
    print(row)
conn.close()
