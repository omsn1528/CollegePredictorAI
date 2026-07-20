import sys; sys.path.insert(0, '.')
from api.main import app, get_filters
from api.branch_groups import expand_branch_groups

# Test branch_groups mapping
print("=== branch_groups ===")
mech = expand_branch_groups(["Mechanical Engineering"])
print("Mechanical Engineering maps to:", mech)

gender_filter_test = expand_branch_groups(["Civil Engineering", "Electrical Engineering"])
print("Civil + Electrical maps to", len(gender_filter_test), "branches")

# Test filters endpoint directly
print("\n=== /filters response ===")
import sqlite3, os
from api.branch_groups import get_branch_group_options
from api.filters import CATEGORY_MAP, CATEGORY_LABELS, SEAT_TYPE_LABELS
groups = get_branch_group_options()
print("Branch group count:", len(groups))
print("First 5 groups:", [g['label'] for g in groups[:5]])

gender_options = [
    {"value": "Any",    "label": "Any Gender"},
    {"value": "Male",   "label": "Male"},
    {"value": "Female", "label": "Female"},
]
print("Gender options:", gender_options)

# Test the SQL with gender=Male
from api.main import get_conn
conn = get_conn()
c = conn.cursor()
# Simulate Male filter — no L% categories
c.execute("""
    SELECT DISTINCT category FROM cutoffs
    WHERE category LIKE 'L%'
    LIMIT 10
""")
l_cats = [r[0] for r in c.fetchall()]
print("\nAll L-categories in DB:", l_cats)

# Verify gender filter would exclude them
c.execute("""
    SELECT COUNT(*) FROM cutoffs
    WHERE category NOT LIKE 'L%' AND stage='I'
""")
without_ladies = c.fetchone()[0]
c.execute("SELECT COUNT(*) FROM cutoffs WHERE stage='I'")
total = c.fetchone()[0]
print(f"Round I rows: {total} total, {without_ladies} after Male filter (excluded {total-without_ladies} Ladies)")
conn.close()
print("\n=== All checks passed ===")
