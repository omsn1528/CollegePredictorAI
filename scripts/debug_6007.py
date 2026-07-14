import sys
from scripts.page_parser import parse_page
import pprint

# Walchand College (6007) is on page 985 (1-indexed) in Round 2 PDF
# Actually, the page_parser expects a zero-indexed page number from pdfplumber.
# But if it takes just the path and page number, let's look at how it works.
import pdfplumber

with pdfplumber.open("pdf/cutoff2025Round2.pdf") as pdf:
    for p_num in [984, 985, 986]:
        page = pdf.pages[p_num]
        text = page.extract_text(layout=True)
        records = parse_page(text)
        
        print(f"\n--- RECORDS FOR PAGE {p_num + 1} ---")
        for r in records:
            print(f"[{r['branch_name']}] {r['seat_type']:<15} {r['category']:<8} Rank: {r['rank']:<6} Pct: {r['percentile']}")
