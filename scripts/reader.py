from pathlib import Path
import pdfplumber

# Project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

PDF_PATH = PROJECT_ROOT / "pdf" / "cutoff2025.pdf"


def get_total_pages():
    """Return total number of pages in the PDF."""
    with pdfplumber.open(PDF_PATH) as pdf:
        return len(pdf.pages)


def read_page(page_number):
    """
    Read one page from the PDF.
    page_number starts from 0.
    """
    with pdfplumber.open(PDF_PATH) as pdf:
        page = pdf.pages[page_number]
        return page.extract_text()