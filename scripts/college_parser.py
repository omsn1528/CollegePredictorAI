import re


def get_college(text):
    """
    Extract:
    - college_code
    - college_name
    - college_type
    - home_university
    """

    college = {
        "college_code": None,
        "college_name": None,
        "college_type": "Unknown",
        "home_university": "Unknown"
    }

    lines = text.splitlines()

    # -------------------------
    # College Code & Name
    # -------------------------
    college_pattern = r"(\d{5})\s*-\s*(.+)"

    for line in lines:

        match = re.match(college_pattern, line.strip())

        if match:
            college["college_code"] = match.group(1)
            college["college_name"] = match.group(2).strip()
            break

    # -------------------------
    # Status Line
    # -------------------------
    for line in lines:

        if line.startswith("Status:"):

            status = line.replace("Status:", "").strip()

            # -------- College Type --------

            if "Government Autonomous" in status:
                college["college_type"] = "Government Autonomous"

            elif "Government" in status:
                college["college_type"] = "Government"

            elif "Minority" in status:
                college["college_type"] = "Minority"

            elif "Un-Aided" in status:
                college["college_type"] = "Private"

            else:
                college["college_type"] = status

            # -------- Home University --------

            if "Home University :" in status:

                parts = status.split("Home University :")

                if len(parts) > 1:
                    college["home_university"] = parts[1].strip()

            break

    return college