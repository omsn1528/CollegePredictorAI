import re

from college_parser import get_college
from table_parser import parse_table
from status_parser import get_status


def parse_page(text):

    lines = text.splitlines()

    college = get_college(text)
    status = get_status(text)

    if college is None:
        return []

    records = []

    current_branch = None
    current_seat_type = "Unknown"

    i = 0

    while i < len(lines):

        line = lines[i].strip()

        # -------------------------
        # Branch
        # -------------------------
        branch_match = re.match(
            r"([0-9]{10}[A-Z]*)\s*-\s*(.+)",
            line
        )

        if branch_match:

            current_branch = {
                "branch_code": branch_match.group(1),
                "branch_name": branch_match.group(2).strip()
            }

            i += 1
            continue

        # -------------------------
        # Seat Type
        # -------------------------
        if (
            "State Level" in line
            or "Home University" in line
            or "Other Than Home University" in line
        ):
            current_seat_type = line

        # -------------------------
        # Table
        # -------------------------
        if line.startswith("Stage"):
            # Use original unstripped line for spatial alignment
            header = lines[i].rstrip()

            j = i + 1

            while (
                j < len(lines)
                and not re.match(r"^(I|II|III|IV|V|VI|VII)\b", lines[j].strip())
            ):
                header += " " + lines[j].strip()
                j += 1

            if j >= len(lines):
                break

            rank = lines[j].rstrip()

            if j + 1 >= len(lines):
                break

            percentile = lines[j + 1].rstrip()

            if current_branch is not None:

                table = parse_table(
                    header,
                    rank,
                    percentile
                )

                for row in table:

                    row["college_code"] = college["college_code"]
                    row["college_name"] = college["college_name"]
                    row["status"] = status

                    row["branch_code"] = current_branch["branch_code"]
                    row["branch_name"] = current_branch["branch_name"]

                    row["seat_type"] = current_seat_type

                    records.append(row)

            else:
                print(
                    f"Warning: No branch found before table near line {i}"
                )

            i = j + 2
            continue

        i += 1

    return records