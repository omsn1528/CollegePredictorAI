import pdfplumber
from pathlib import Path

from reader import read_page
from page_parser import parse_page
from csv_writer import save_csv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PDF_PATH = PROJECT_ROOT / "pdf" / "cutoff2025.pdf"

all_records = []

with pdfplumber.open(PDF_PATH) as pdf:

    total_pages = len(pdf.pages)

    print(f"Total Pages: {total_pages}")

    for page in range(total_pages):

        print(f"Parsing Page {page + 1}/{total_pages}")

        text = read_page(page)

        records = parse_page(text)

        all_records.extend(records)

print()
print(f"Total Records: {len(all_records)}")

save_csv(all_records)