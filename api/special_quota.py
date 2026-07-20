"""
Special Quota → official MHT CET category code mapping.

Built from actual categories present in the DB (verified 2025-07).
Only maps codes that have real data rows.

Usage:
    from api.special_quota import expand_special_quota

    codes = expand_special_quota(special_quota="DEF", base_category="SEBC")
    # → ["DEFSEBCS", "DEFRSEBC"]
"""

from typing import Optional

# ── Defence mapping ────────────────────────────────────────────────────────────
# Key   = user-facing category label (matches CATEGORY_MAP keys in filters.py)
# Value = list of official DB category codes for this special quota + base cat
#
# Notes from DB audit:
#   - DEFOPENS only (no DEFOPENH/O in DB)
#   - SEBC defence has BOTH DEFSEBCS and DEFRSEBC (district reserved variant)
#   - OBC defence has BOTH DEFOBCS and DEFROBCS (district reserved)
#   - SC  defence has BOTH DEFSCS  and DEFRSCS
#   - ST  defence: only DEFSTS (very few rows — 2 rows total)
#   - VJ  defence: DEFRVJS only
#   - NT1/2/3 defence: DEFRNT1S/DEFRNT2S/DEFRNT3S
#   - EWS defence: NOT in DB — falls back gracefully (returns empty → no results hint)

DEFENCE_MAP: dict[str, list[str]] = {
    "OPEN":    ["DEFOPENS"],
    "OBC":     ["DEFOBCS",  "DEFROBCS"],
    "SEBC":    ["DEFSEBCS", "DEFRSEBC"],
    "SC":      ["DEFSCS",   "DEFRSCS"],
    "ST":      ["DEFSTS"],
    "NT1":     ["DEFRNT1S"],
    "NT2":     ["DEFRNT2S"],
    "NT3":     ["DEFRNT3S"],
    "VJ":      ["DEFRVJS"],
    "EWS":     [],    # Not in DB — will return no results with appropriate hint
    "TFWS":    [],    # Not applicable
    "PWD":     [],    # Not applicable
    "ORPHAN":  [],    # Not applicable
    "MI":      [],    # Not applicable
    "DEFENCE": [],    # Already defence — don't double-apply
}

# ── PWD mapping ────────────────────────────────────────────────────────────────
# Notes from DB audit:
#   - OPEN pwd: PWDOPENH + PWDOPENS
#   - OBC  pwd: PWDOBCH + PWDOBCS + PWDROBC (district reserved)
#   - SEBC pwd: PWDSEBCS + PWDRSEBC
#   - SC   pwd: PWDSCH + PWDSCS + PWDRSCH + PWDRSCS
#   - ST   pwd: PWDRSTH + PWDRSTS (reserved, very few rows)
#   - NT1  pwd: PWDRNT1S
#   - NT2  pwd: PWDRNT2S
#   - NT3  pwd: PWDRNT3S
#   - VJ   pwd: PWDRVJS
#   - EWS  pwd: NOT in DB

PWD_MAP: dict[str, list[str]] = {
    "OPEN":    ["PWDOPENH",  "PWDOPENS"],
    "OBC":     ["PWDOBCH",   "PWDOBCS",  "PWDROBC"],
    "SEBC":    ["PWDSEBCS",  "PWDRSEBC"],
    "SC":      ["PWDSCH",    "PWDSCS",   "PWDRSCH",  "PWDRSCS"],
    "ST":      ["PWDRSTH",   "PWDRSTS"],
    "NT1":     ["PWDRNT1S"],
    "NT2":     ["PWDRNT2S"],
    "NT3":     ["PWDRNT3S"],
    "VJ":      ["PWDRVJS"],
    "EWS":     [],    # Not in DB
    "TFWS":    [],    # Not applicable
    "PWD":     [],    # Already PWD — don't double-apply
    "ORPHAN":  [],    # Not applicable
    "MI":      [],    # Not applicable
    "DEFENCE": [],    # Not applicable
}

# ── Orphan mapping ─────────────────────────────────────────────────────────────
# Single universal code — does not vary by base category
ORPHAN_CODES: list[str] = ["ORPHAN"]


# ── Master lookup ──────────────────────────────────────────────────────────────

SPECIAL_QUOTA_MAP: dict[str, dict] = {
    "DEF":    DEFENCE_MAP,
    "PWD":    PWD_MAP,
    # Orphan handled separately (category-independent)
}

# User-facing label → internal key
SPECIAL_QUOTA_OPTIONS = [
    {"value": "None",   "label": "None"},
    {"value": "DEF",    "label": "Defence (DEF)"},
    {"value": "PWD",    "label": "Persons with Disability (PWD)"},
    {"value": "ORPHAN", "label": "Orphan"},
]


def expand_special_quota(
    special_quota: Optional[str],
    base_category: str,
) -> Optional[list[str]]:
    """
    Map (special_quota, base_category) → list of official DB category codes.

    Returns:
        None  → no special quota, use normal category flow
        []    → special quota chosen but no codes exist for this combination
                (caller should show a friendly "no data" message)
        [...]  → list of DB category codes to use in WHERE category IN (...)
    """
    if not special_quota or special_quota.lower() in ("none", "", "any"):
        return None  # Normal flow — no special quota

    sq = special_quota.upper()

    if sq == "ORPHAN":
        return ORPHAN_CODES  # Always same codes regardless of base category

    mapping = SPECIAL_QUOTA_MAP.get(sq)
    if mapping is None:
        return None  # Unknown quota — fall through to normal

    # Normalize base_category to uppercase
    cat = base_category.upper().strip()
    codes = mapping.get(cat, [])
    return codes  # May be empty list if combination doesn't exist in DB
