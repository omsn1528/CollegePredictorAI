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
#
# IMPORTANT: PWD and PWDR are SEPARATE seat pools under Maharashtra CAP rules.
#
# PWD  = category-specific PWD seats (e.g. PWDNT2S, PWDSEBCS)
#        These are allocated FIRST if they exist for the candidate's category.
#
# PWDR = PWD Reserved seats (e.g. PWDRNT2S, PWDRSEBC)
#        These act as a FALLBACK when category-specific PWD seats are absent
#        at a particular college (e.g. COEP, VJTI, Walchand, PICT typically
#        only have PWDR codes, not category-specific PWD codes).
#
# The backend must search BOTH, in priority order:
#   1. Primary PWD codes  (category-specific)
#   2. Fallback PWDR codes (reserved pool)
#
# This is done by combining both lists into a single IN (...) clause.
# The SQL returns rows for whichever codes actually exist in the DB for that
# college — the candidate is eligible for either pool.
#
# DB categories verified present (2025-07 audit):
#   PWD primary  : PWDOPENH, PWDOPENS, PWDOBCH, PWDOBCS, PWDSEBCS,
#                  PWDSCH, PWDSCS
#   PWDR fallback: PWDRNT1S, PWDRNT2S, PWDRNT3S, PWDROBC, PWDRSCH,
#                  PWDRSCS, PWDRSEBC, PWDRSTH, PWDRSTS, PWDRVJS

# Primary (category-specific) PWD codes
_PWD_PRIMARY: dict[str, list[str]] = {
    "OPEN":    ["PWDOPENH", "PWDOPENS"],
    "OBC":     ["PWDOBCH",  "PWDOBCS"],
    "SEBC":    ["PWDSEBCS"],
    "SC":      ["PWDSCH",   "PWDSCS"],
    "ST":      [],           # No primary PWD-ST in DB — goes straight to PWDR
    "NT1":     [],           # No primary PWD-NT1 in DB — goes straight to PWDR
    "NT2":     [],           # No primary PWD-NT2 in DB — goes straight to PWDR
    "NT3":     [],           # No primary PWD-NT3 in DB — goes straight to PWDR
    "VJ":      [],           # No primary PWD-VJ  in DB — goes straight to PWDR
    "EWS":     [],
    "TFWS":    [],
    "PWD":     [],
    "ORPHAN":  [],
    "MI":      [],
    "DEFENCE": [],
}

# Fallback (reserved pool) PWDR codes
_PWDR_FALLBACK: dict[str, list[str]] = {
    "OPEN":    ["PWDROPENS"],
    "OBC":     ["PWDROBC"],
    "SEBC":    ["PWDRSEBC"],
    "SC":      ["PWDRSCH", "PWDRSCS"],
    "ST":      ["PWDRSTH", "PWDRSTS"],
    "NT1":     ["PWDRNT1S"],
    "NT2":     ["PWDRNT2S"],
    "NT3":     ["PWDRNT3S"],
    "VJ":      ["PWDRVJS"],
    "EWS":     [],
    "TFWS":    [],
    "PWD":     [],
    "ORPHAN":  [],
    "MI":      [],
    "DEFENCE": [],
}

# Combined PWD_MAP: primary codes first, then fallback — SQL uses IN (...) so
# the DB returns results from whichever codes exist at each college.
PWD_MAP: dict[str, list[str]] = {
    cat: _PWD_PRIMARY.get(cat, []) + _PWDR_FALLBACK.get(cat, [])
    for cat in set(list(_PWD_PRIMARY.keys()) + list(_PWDR_FALLBACK.keys()))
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

    For PWD: returns primary PWD codes + PWDR fallback codes combined.
    The SQL engine returns whichever codes are actually present per college,
    so a candidate with NT2+PWD will see PWDRNT2S results at colleges like
    COEP/VJTI that don't have PWDNT2S seats — matching actual CAP rules.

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
