import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def save_csv(records):

    output = PROJECT_ROOT / "output" / "all_cutoffs.csv"

    if not records:
        print("No records found.")
        return

    with open(output, "w", newline="", encoding="utf-8") as f:

        writer = csv.DictWriter(
            f,
            fieldnames=records[0].keys()
        )

        writer.writeheader()

        writer.writerows(records)

    print(f"\nCSV saved to:\n{output}")