"""
Category mapping for MHT CET CAP seat codes.

The 'category' column in the DB is a compound seat code, e.g.:
  GOPENS   = G (Govt quota) + OPEN + S (State Level)
  GOPENH   = G (Govt quota) + OPEN + H (Home University)
  GOPENO   = G (Govt quota) + OPEN + O (Other University)
  LOPENS   = L (Ladies quota) + OPEN + S (State Level)
  DEFOPENS = DEF (Defence) + OPEN + S (State Level)

This module maps friendly UI category names → all matching DB seat codes.
The seat_type column is handled separately as a DB filter.
"""

# Friendly category name → list of all matching DB seat codes
CATEGORY_MAP: dict[str, list[str]] = {

    "OPEN": [
        "GOPENS", "GOPENO", "GOPENH",
        "LOPENS", "LOPENO", "LOPENH",
    ],

    "OBC": [
        "GOBCS", "GOBCO", "GOBCH",
        "LOBCS", "LOBCO", "LOBCH",
    ],

    "SC": [
        "GSCS", "GSCO", "GSCH",
        "LSCS", "LSCO", "LSCH",
    ],

    "ST": [
        "GSTS", "GSTO", "GSTH",
        "LSTS", "LSTO", "LSTH",
    ],

    "EWS": [
        "EWS",
    ],

    "SEBC": [
        "GSEBCS", "GSEBCO", "GSEBCH",
        "LSEBCS", "LSEBCO", "LSEBCH",
    ],

    "NT1": [
        "GNT1S", "GNT1O", "GNT1H",
        "LNT1S", "LNT1O", "LNT1H",
    ],

    "NT2": [
        "GNT2S", "GNT2O", "GNT2H",
        "LNT2S", "LNT2O", "LNT2H",
    ],

    "NT3": [
        "GNT3S", "GNT3O", "GNT3H",
        "LNT3S", "LNT3O", "LNT3H",
    ],

    "VJ": [
        "GVJS", "GVJO", "GVJH",
        "LVJS", "LVJO", "LVJH",
    ],

    # ── Defence quota ──────────────────────────────────────────────────────────
    # All DEF* codes — for candidates who have defence background
    "DEFENCE": [
        "DEFOPENS",
        "DEFOBCS",  "DEFROBCS",
        "DEFSCS",   "DEFRSCS",
        "DEFSTS",
        "DEFSEBCS", "DEFRSEBC",
        "DEFRNT1S", "DEFRNT2S", "DEFRNT3S",
        "DEFRVJS",
    ],

    "TFWS": [
        "TFWS",
    ],

    "PWD": [
        "PWDOPENS", "PWDOPENH",
        "PWDOBCS",  "PWDOBCH",
        "PWDSCS",   "PWDSCH",
        "PWDSEBCS",
        "PWDRSCS",  "PWDRSCH",
        "PWDROBC",  "PWDRVJS",
        "PWDRNT1S", "PWDRNT2S", "PWDRNT3S",
        "PWDRSTH",  "PWDRSTS",
        "PWDRSEBC",
    ],

    "ORPHAN": [
        "ORPHAN",
    ],

    "MI": [
        "MI",
    ],
}

# Friendly labels shown in the UI dropdown
CATEGORY_LABELS: dict[str, str] = {
    "OPEN":    "Open (General)",
    "OBC":     "OBC",
    "SC":      "SC",
    "ST":      "ST",
    "EWS":     "EWS",
    "SEBC":    "SEBC",
    "NT1":     "NT1 / NT-B",
    "NT2":     "NT2 / NT-C",
    "NT3":     "NT3 / NT-D",
    "VJ":      "VJ / NT-A",
    "DEFENCE": "Defence Quota",
    "TFWS":    "TFWS (Tuition Fee Waiver)",
    "PWD":     "PWD",
    "ORPHAN":  "Orphan",
    "MI":      "Minority Institute (MI)",
}

# Friendly seat-type labels for the UI dropdown
SEAT_TYPE_LABELS: dict[str, str] = {
    "State Level":
        "State Level",
    "Home University Seats Allotted to Home University Candidates":
        "Home Univ. → Home Candidates",
    "Home University Seats Allotted to Other Than Home University Candidates":
        "Home Univ. → Other Candidates",
    "Other Than Home University Seats Allotted to Home University Candidates":
        "Other Univ. → Home Candidates",
    "Other Than Home University Seats Allotted to Other Than Home University Candidates":
        "Other Univ. → Other Candidates",
}


def get_seat_codes(category: str | None) -> list[str] | None:
    """
    Convert a friendly category name to the list of DB seat codes.
    Returns None if category is blank (no filter).
    Returns []  if the category key is unknown (will produce 0 DB results).
    """
    if not category:
        return None
    return CATEGORY_MAP.get(category.upper(), [])