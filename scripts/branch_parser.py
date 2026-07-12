import re


def get_branches(text):
    """
    Extract all branch codes and branch names from one PDF page.

    Supports branch codes like:
    0100224210
    0302524270U
    0302524270T
    0302524270ABC
    """

    # 10 digits followed by zero or more capital letters
    pattern = r"([0-9]{10}[A-Z]*)\s*-\s*(.+)"

    branches = []

    for line in text.splitlines():

        line = line.strip()

        match = re.match(pattern, line)

        if match:
            branches.append({
                "branch_code": match.group(1),
                "branch_name": match.group(2).strip()
            })

    return branches
