import sqlite3
conn = sqlite3.connect('database/college.db')
c = conn.cursor()

# Schema
c.execute("SELECT sql FROM sqlite_master WHERE type='table' ORDER BY name")
for row in c.fetchall():
    if row[0]:
        print(row[0])
        print()

# Counts
c.execute("SELECT stage, COUNT(*) FROM cutoffs GROUP BY stage ORDER BY stage")
print("Stage counts:", c.fetchall())

c.execute("SELECT COUNT(*) FROM colleges")
print("College count:", c.fetchone()[0])

# Sample cutoff row
c.execute("SELECT * FROM cutoffs LIMIT 1")
row = c.fetchone()
cols = [d[0] for d in c.description]
print("\nCutoff columns:", cols)

# Sample college row
c.execute("SELECT * FROM colleges LIMIT 1")
row = c.fetchone()
cols = [d[0] for d in c.description]
print("College columns:", cols)

conn.close()
