import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT = PROJECT_ROOT / "database" / "college_metadata.csv"
OUTPUT = PROJECT_ROOT / "database" / "college_metadata_filled.csv"


def detect_college_type(name):
    name = name.lower()

    if "government" in name:
        return "Government"

    if "university" in name:
        return "University"

    if "deemed" in name:
        return "Deemed University"

    return "Private"


def detect_autonomous(name):
    name = name.lower()

    keywords = [
        "autonomous",
        "coep",
        "vjti",
        "walchand",
        "sggs"
    ]

    for k in keywords:
        if k in name:
            return "Yes"

    return "No"


def detect_minority(name):
    name = name.lower()

    if "gujarati" in name:
        return "Gujarati"

    if "muslim" in name:
        return "Muslim"

    if "christian" in name:
        return "Christian"

    if "jain" in name:
        return "Jain"

    if "sikh" in name:
        return "Sikh"

    if "linguistic" in name:
        return "Linguistic"

    return "No"


def detect_district(name):

    if "," in name:
        return name.split(",")[-1].strip()

    return ""


with open(INPUT, "r", encoding="utf-8") as f:

    reader = csv.DictReader(f)

    rows = list(reader)

for row in rows:

    row["district"] = detect_district(row["college_name"])

    row["college_type"] = detect_college_type(
        row["college_name"]
    )

    row["autonomous"] = detect_autonomous(
        row["college_name"]
    )

    row["minority"] = detect_minority(
        row["college_name"]
    )

with open(OUTPUT, "w", newline="", encoding="utf-8") as f:

    writer = csv.DictWriter(
        f,
        fieldnames=rows[0].keys()
    )

    writer.writeheader()

    writer.writerows(rows)

print("Metadata generated successfully.")
print(OUTPUT)