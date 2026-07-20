import sqlite3

conn = sqlite3.connect('database/college.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()

# All categories in DB
c.execute("SELECT DISTINCT category FROM cutoffs ORDER BY category")
all_cats = [r[0] for r in c.fetchall()]

print("=== DEF categories ===")
for cat in all_cats:
    if cat.startswith('DEF'):
        c.execute("SELECT COUNT(*) FROM cutoffs WHERE category=?", (cat,))
        cnt = c.fetchone()[0]
        print(f"  {cat:<20} {cnt} rows")

print("\n=== PWD categories ===")
for cat in all_cats:
    if cat.startswith('PWD'):
        c.execute("SELECT COUNT(*) FROM cutoffs WHERE category=?", (cat,))
        cnt = c.fetchone()[0]
        print(f"  {cat:<20} {cnt} rows")

print("\n=== ORPHAN / MI / TFWS ===")
for cat in all_cats:
    if cat in ('ORPHAN', 'MI', 'TFWS'):
        c.execute("SELECT COUNT(*) FROM cutoffs WHERE category=?", (cat,))
        cnt = c.fetchone()[0]
        print(f"  {cat:<20} {cnt} rows")

print("\n=== All categories for reference ===")
for cat in all_cats:
    print(f"  {cat}")

conn.close()
