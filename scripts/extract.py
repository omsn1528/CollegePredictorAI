from reader import read_page
from page_parser import parse_page
from csv_writer import save_csv

text = read_page(0)

records = parse_page(text)

print(f"Records Found : {len(records)}")

save_csv(records)