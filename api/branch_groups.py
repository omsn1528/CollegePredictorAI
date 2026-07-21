"""
Branch group → exact DB branch name mapping.
22 user-facing groups → all official DTE branch names.

Usage:
    from api.branch_groups import BRANCH_GROUPS, expand_branch_groups

    db_branches = expand_branch_groups(["Mechanical Engineering", "Civil Engineering"])
    # → ["Mechanical Engineering", "Mechanical Engineering Automobile", ...]
"""

from typing import List, Optional

# ── 22 user-facing groups ─────────────────────────────────────────────────────
# Keys are the values sent from the frontend.
# Values are lists of EXACT branch_name strings stored in the DB.

BRANCH_GROUPS: dict[str, list[str]] = {
    "Computer Engineering": [
        "Computer Engineering",
        "Computer Engineering (Software Engineering)",
        "Computer Technology",
        "Computer Engineering (Regional Language)",  # 2025-26 new
    ],
    "Computer Science": [
        "Computer Science",
        "Computer Science and Engineering",
        "Computer Science and Business Systems",
        "Computer Science and Design",
        "Computer Science and Information Technology",
        "Computer Science and Technology",
    ],
    "AI / Data Science / ML": [
        "Artificial Intelligence",
        "Artificial Intelligence (AI) and Data Science",
        "Artificial Intelligence and Data Science",
        "Artificial Intelligence and Machine Learning",
        "Computer Science and Engineering (Artificial Intelligence)",
        "Computer Science and Engineering (Artificial Intelligence and Data Science)",
        "Computer Science and Engineering(Artificial Intelligence and Machine Learning)",
        "Computer Science and Engineering(Data Science)",
        "Data Science",
        "Data Engineering",
    ],
    "CS (AI/DS/ML/Cyber/IoT)": [
        "Cyber Security",
        "Computer Science and Engineering (Cyber Security)",
        "Computer Science and Engineering(Cyber Security)",
        "Computer Science and Engineering (IoT)",
        "Computer Science and Engineering (Internet of Things and Cyber Security Including Block Chain",
        "Industrial IoT",
        "Internet of Things (IoT)",
        "5G",
    ],
    "Civil Engineering": [
        "Civil Engineering",
        "Civil Engineering (Structural Engineering)",
        "Civil Engineering and Planning",
        "Civil and Environmental Engineering",
        "Civil and infrastructure Engineering",
        "Structural Engineering",
        "Civil Engineering with Computer Application",  # 2025-26 new
    ],
    "Mechanical Engineering": [
        "Mechanical Engineering",
        "Mechanical Engineering Automobile",
        "Mechanical Engineering[Sandwich]",
        "Mechanical & Automation Engineering",
        "Mechanical and Automation Engineering",
        "Mechanical and Mechatronics Engineering (Additive Manufacturing)",
        "Mechatronics Engineering",
        "MECHANICAL AND RAIL ENGINEERING",  # 2025-26 new
    ],
    "Electronics Engineering": [
        "Electronics Engineering",
        "Electronics Engineering ( VLSI Design and Technology)",
        "Electronics and Communication Engineering",
        "Electronics and Communication (Advanced Communication Technology)",
        "Electronics and Communication(Advanced Communication Technology)",
        "Electronics and Telecommunication Engg",
        "Electronics and Biomedical Engineering",
        "Electronics and Computer Engineering",
        "Electronics and Computer Science",
        "VLSI",
        "Electronics & Telecommunication Engineering",          # 2025-26 new
        "ELECTRONICS AND COMMUNICATION ENGINEERING (BIO-MEDICAL ENGINEERING)",  # 2025-26 new
    ],
    "Electrical Engineering": [
        "Electrical Engineering",
        "Electrical and Electronics Engineering",
        "Electrical and Computer Engineering",
        "Electrical Engg[Electronics and Power]",
        "Electrical, Electronics and Power",
    ],
    "Robotics & Automation": [
        "Robotics and Automation",
        "Robotics and Artificial Intelligence",
        "Automation and Robotics",
    ],
    "Information Technology": [
        "Information Technology",
    ],
    "Automobile Engineering": [
        "Automobile Engineering",
    ],
    "Chemical Engineering": [
        "Chemical Engineering",
        "Petro Chemical Engineering",
    ],
    "Biotechnology": [
        "Bio Technology",
        "Bio Medical Engineering",
    ],
    "Instrumentation": [
        "Instrumentation Engineering",
        "Instrumentation and Control Engineering",
    ],
    "Production & Manufacturing": [
        "Production Engineering",
        "Production Engineering[Sandwich]",
        "Manufacturing Science and Engineering",
    ],
    "Textile": [
        "Textile Engineering / Technology",
        "Textile Technology",
        "Textile Chemistry",
        "Technical Textiles",
        "Man Made Textile Technology",
        "Fibres and Textile Processing Technology",
    ],
    "Polymer & Plastic": [
        "Polymer Engineering and Technology",
        "Plastic Technology",
        "Plastic and Polymer Engineering",
    ],
    "Food Technology": [
        "Food Engineering",
        "Food Engineering and Technology",
        "Food Technology",
        "Food Technology And Management",
    ],
    "Aeronautical & Fire Safety": [
        "Aeronautical Engineering",
        "Fire Engineering",
        "Safety and Fire Engineering",
    ],
    "Agriculture & Mining": [
        "Agricultural Engineering",
        "Mining Engineering",
    ],
    # Special aggregate group — all traditional branches
    "Core Engineering": [
        "Mechanical Engineering",
        "Mechanical Engineering Automobile",
        "Mechanical Engineering[Sandwich]",
        "Mechanical & Automation Engineering",
        "Mechanical and Automation Engineering",
        "Mechanical and Mechatronics Engineering (Additive Manufacturing)",
        "Mechatronics Engineering",
        "MECHANICAL AND RAIL ENGINEERING",             # 2025-26 new
        "Civil Engineering",
        "Civil Engineering (Structural Engineering)",
        "Civil Engineering and Planning",
        "Civil and Environmental Engineering",
        "Civil and infrastructure Engineering",
        "Structural Engineering",
        "Civil Engineering with Computer Application", # 2025-26 new
        "Electrical Engineering",
        "Electrical and Electronics Engineering",
        "Electrical and Computer Engineering",
        "Electrical Engg[Electronics and Power]",
        "Electrical, Electronics and Power",
        "Chemical Engineering",
        "Petro Chemical Engineering",
        "Production Engineering",
        "Production Engineering[Sandwich]",
        "Manufacturing Science and Engineering",
        "Instrumentation Engineering",
        "Instrumentation and Control Engineering",
        "Automobile Engineering",
        "Textile Engineering / Technology",
        "Textile Technology",
        "Man Made Textile Technology",
        "Metallurgy and Material Technology",
        "Mining Engineering",
        "Agricultural Engineering",
    ],
    # Catch-all for uncommon branches
    "Other Engineering": [
        "Dyestuff Technology",
        "Oil Technology",
        "Oil Fats and Waxes Technology",
        "Oil and Paints Technology",
        "Oil,Oleochemicals and Surfactants Technology",
        "Paints Technology",
        "Surface Coating Technology",
        "Pharmaceutical and Fine Chemical Technology",
        "Pharmaceuticals Chemistry and Technology",
        "Paper and Pulp Technology",
        "Printing and Packing Technology",
        "Fashion Technology",
        "Architectural Assistantship",
        "Dyestuff Technology",
        "Metallurgy and Material Technology",
    ],
}

# Ordered list for the UI dropdown (display order matters)
BRANCH_GROUP_ORDER = [
    "Computer Engineering",
    "Computer Science",
    "AI / Data Science / ML",
    "CS (AI/DS/ML/Cyber/IoT)",
    "Information Technology",
    "Civil Engineering",
    "Mechanical Engineering",
    "Electronics Engineering",
    "Electrical Engineering",
    "Robotics & Automation",
    "Automobile Engineering",
    "Chemical Engineering",
    "Biotechnology",
    "Instrumentation",
    "Production & Manufacturing",
    "Textile",
    "Polymer & Plastic",
    "Food Technology",
    "Aeronautical & Fire Safety",
    "Agriculture & Mining",
    "Core Engineering",
    "Other Engineering",
]


def expand_branch_groups(selected_groups: Optional[List[str]]) -> Optional[List[str]]:
    """
    Map user-selected group names to the exact DB branch_name strings.

    Args:
        selected_groups: List of group keys (e.g. ["Mechanical Engineering", "Civil Engineering"])
                         or None/empty to mean "all branches".

    Returns:
        Deduplicated list of exact DB branch names, or None if no filter should be applied.
    """
    if not selected_groups:
        return None

    db_branches: set[str] = set()
    for group in selected_groups:
        mapped = BRANCH_GROUPS.get(group, [])
        db_branches.update(mapped)

    return list(db_branches) if db_branches else None


def get_branch_group_options() -> list[dict]:
    """Return ordered list of {value, label} for the frontend dropdown."""
    return [
        {"value": key, "label": key}
        for key in BRANCH_GROUP_ORDER
        if key in BRANCH_GROUPS
    ]
