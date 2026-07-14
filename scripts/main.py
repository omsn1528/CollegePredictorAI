"""
College Predictor API
----------------------
Provides two main endpoints for the frontend:

GET  /filters   -> returns all dropdown option lists (branches, districts, etc.)
POST /predict   -> takes user inputs and returns matching colleges with a
                    Safe / Moderate / Reach classification.

The frontend should NOT need to know about raw database category codes
(GOPENS, LNT2S, etc.) or the long PDF "status" string. This file hides
that complexity behind a simple, friendly API.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import sqlite3
from pathlib import Path

app = FastAPI(title="MHT CET College Predictor API")

# Allow the React frontend (running on a different port/domain) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your deployed frontend URL later
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "database" / "college.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ======================================================================
# CATEGORY MAPPING
# ----------------------------------------------------------------------
# The database stores raw CET category codes like GOPENS, LOPENH, GSCO...
# The frontend should only show: Open, OBC, SC, ST, VJ, NT1, NT2, NT3,
# EWS, TFWS, Defence, PWD  (+ Any).
#
# Each user-facing category maps to a LIST of raw codes that should be
# searched together (gender-neutral by default; "Female" adds the L-
# prefixed ladies codes automatically, per your earlier decision).
# ======================================================================

CATEGORY_MAP = {
    "OPEN": ["GOPENS", "GOPENH", "GOPENO"],
    "OBC": ["GOBCS", "GOBCH", "GOBCO"],
    "SC": ["GSCS", "GSCH", "GSCO"],
    "ST": ["GSTS", "GSTH", "GSTO"],
    "VJ": ["GVJS", "GVJH", "GVJO"],
    "NT1": ["GNT1S", "GNT1H", "GNT1O"],
    "NT2": ["GNT2S", "GNT2H", "GNT2O"],
    "NT3": ["GNT3S", "GNT3H", "GNT3O"],
    "SEBC": ["GSEBCS", "GSEBCH", "GSEBCO"],
    "EWS": ["EWS"],
    "TFWS": ["TFWS"],
    "DEFENCE": [
        "DEFOPENS", "DEFOBCS", "DEFRNT1S", "DEFRNT2S", "DEFRNT3S",
        "DEFROBCS", "DEFRSCS", "DEFRSEBC", "DEFRVJS", "DEFSCS",
        "DEFSEBCS", "DEFSTS"
    ],
    "PWD": [
        "PWDOBCH", "PWDOBCS", "PWDOPENH", "PWDOPENS", "PWDRNT1S",
        "PWDRNT2S", "PWDRNT3S", "PWDROBC", "PWDRSCH", "PWDRSCS",
        "PWDRSEBC", "PWDRSTH", "PWDRSTS", "PWDRVJS", "PWDSCH",
        "PWDSCS", "PWDSEBCS"
    ],
    "ORPHAN": ["ORPHAN"],
    "MI": ["MI"],
}

# Ladies-quota equivalents, added automatically when gender = Female,
# so a female user sees the best of (general codes + ladies codes).
LADIES_CATEGORY_MAP = {
    "OPEN": ["LOPENS", "LOPENH", "LOPENO"],
    "OBC": ["LOBCS", "LOBCH", "LOBCO"],
    "SC": ["LSCS", "LSCH", "LSCO"],
    "ST": ["LSTS", "LSTH", "LSTO"],
    "VJ": ["LVJS", "LVJH", "LVJO"],
    "NT1": ["LNT1S", "LNT1H", "LNT1O"],
    "NT2": ["LNT2S", "LNT2H", "LNT2O"],
    "NT3": ["LNT3S", "LNT3H", "LNT3O"],
    "SEBC": ["LSEBCS", "LSEBCH", "LSEBCO"],
}


def resolve_categories(category: Optional[str], gender: Optional[str]) -> Optional[List[str]]:
    """Convert a friendly category name + gender into raw DB category codes."""
    if not category or category.lower() == "any":
        return None

    key = category.strip().upper()
    codes = list(CATEGORY_MAP.get(key, []))

    if gender and gender.strip().lower() == "female":
        codes.extend(LADIES_CATEGORY_MAP.get(key, []))

    return codes or None


def derive_college_type(status: str) -> str:
    """Government / Private / University / Deemed University, from the status string."""
    if not status:
        return "Unknown"
    s = status.lower()
    if "government" in s:
        return "Government"
    if "deemed" in s:
        return "Deemed University"
    if "university" in s:
        return "University"
    return "Private"


def derive_autonomous(status: str) -> bool:
    return bool(status) and "autonomous" in status.lower()


def derive_minority(status: str) -> Optional[str]:
    """Returns the minority type if present, otherwise None."""
    if not status:
        return None
    s = status.lower()
    for label in ["gujarathi", "gujar", "hindi", "malyalam", "sindhi", "tamil", "punjabi"]:
        if label in s:
            return label.title()
    if "muslim" in s:
        return "Muslim"
    if "christian" in s:
        return "Christian"
    if "jain" in s:
        return "Jain"
    if "roman catholics" in s:
        return "Christian"
    return None


def classify_chance(user_percentile: float, cutoff_percentile: float) -> str:
    """
    Safe / Moderate / Reach, based on the gap between the user's percentile
    and the college's cutoff percentile for that seat.
    """
    diff = user_percentile - cutoff_percentile

    if diff >= 2.0:
        return "Safe"
    elif diff >= -2.0:
        return "Moderate"
    else:
        return "Reach"


# ======================================================================
# /filters  -  powers all dropdowns on the frontend
# ======================================================================

@app.get("/")
def home():
    return {"status": "running", "service": "MHT CET College Predictor API"}


@app.get("/filters")
def get_filters():
    """
    Returns all dropdown option lists, built dynamically from the
    database so the frontend never needs hardcoded lists.
    """
    conn = get_conn()
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT branch_name FROM cutoffs ORDER BY branch_name")
    branches = [r["branch_name"] for r in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT seat_type FROM cutoffs ORDER BY seat_type")
    seat_types = [r["seat_type"] for r in cursor.fetchall()]

    # Regions and districts from the colleges metadata table
    cursor.execute("SELECT DISTINCT region FROM colleges WHERE region IS NOT NULL AND region != '' ORDER BY region")
    regions = [{"value": r["region"], "label": r["region"]} for r in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT district FROM colleges WHERE district IS NOT NULL AND district != '' ORDER BY district")
    districts = [r["district"] for r in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT college_type FROM colleges WHERE college_type IS NOT NULL AND college_type != '' ORDER BY college_type")
    college_types = [r["college_type"] for r in cursor.fetchall()]

    conn.close()

    return {
        "categories": [
            "Open", "OBC", "SC", "ST", "VJ", "NT1", "NT2", "NT3",
            "SEBC", "EWS", "TFWS", "Defence", "PWD"
        ],
        "genders": ["Male", "Female"],
        "branches": branches,
        "regions": regions,
        "districts": districts,
        "college_types": college_types,
        "seat_types": seat_types,
        "chances": ["Safe", "Moderate", "Reach"],
        "max_results_options": [10, 25, 50, 100],
    }


# ======================================================================
# /predict  -  the main search endpoint
# ======================================================================

class PredictRequest(BaseModel):
    percentile: float = Field(..., ge=0, le=100)
    category: Optional[str] = None       # "Open", "OBC", ... or None/"Any"
    gender: Optional[str] = None         # "Male" / "Female"
    branch: Optional[str] = None         # partial match, e.g. "Computer"
    region: Optional[str] = None         # "Mumbai Region", "Pune Region", etc.
    district: Optional[str] = None
    college_type: Optional[str] = None   # "Government" / "Private" / ...
    seat_type: Optional[str] = None
    chance: Optional[str] = None         # "Safe" / "Moderate" / "Reach"
    limit: int = 50


@app.post("/predict")
def predict(req: PredictRequest):

    conn = get_conn()
    cursor = conn.cursor()

    # JOIN with colleges table to get region and district metadata
    query = """
        SELECT
            c.college_code, c.college_name, c.status,
            c.branch_code, c.branch_name,
            c.seat_type, c.stage, c.category,
            c.rank, c.percentile,
            COALESCE(col.region, '') AS region,
            COALESCE(col.district, '') AS district
        FROM cutoffs c
        LEFT JOIN colleges col ON c.college_code = col.college_code
        WHERE c.percentile <= ?
    """
    params: List = [req.percentile]

    # Category (+ gender ladies-quota expansion)
    codes = resolve_categories(req.category, req.gender)
    if codes:
        placeholders = ",".join("?" for _ in codes)
        query += f" AND c.category IN ({placeholders})"
        params.extend(codes)

    # Branch (partial match)
    if req.branch and req.branch.strip().lower() != "any":
        query += " AND c.branch_name LIKE ?"
        params.append(f"%{req.branch.strip()}%")

    # Region filter (exact match on colleges.region)
    if req.region and req.region.strip().lower() != "any":
        query += " AND col.region = ?"
        params.append(req.region.strip())

    # District (partial match on colleges.district or college_name)
    if req.district and req.district.strip().lower() != "any":
        query += " AND (col.district LIKE ? OR c.college_name LIKE ?)"
        params.append(f"%{req.district.strip()}%")
        params.append(f"%, {req.district.strip()}")

    # Seat type
    if req.seat_type and req.seat_type.strip().lower() != "any":
        query += " AND c.seat_type LIKE ?"
        params.append(f"%{req.seat_type.strip()}%")

    query += " ORDER BY c.percentile DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    results = []

    for row in rows:
        status = row["status"] or ""
        college_type = derive_college_type(status)

        # College type filter applied in Python since it's derived, not stored
        if req.college_type and req.college_type.strip().lower() != "any":
            if college_type.lower() != req.college_type.strip().lower():
                continue

        chance = classify_chance(req.percentile, row["percentile"])

        # Chance filter
        if req.chance and req.chance.strip().lower() != "any":
            if chance.lower() != req.chance.strip().lower():
                continue

        results.append({
            "college_code": row["college_code"],
            "college_name": row["college_name"],
            "branch_code": row["branch_code"],
            "branch_name": row["branch_name"],
            "seat_type": row["seat_type"],
            "stage": row["stage"],
            "category": row["category"],
            "rank": row["rank"],
            "cutoff_percentile": row["percentile"],
            "user_percentile": req.percentile,
            "difference": round(req.percentile - row["percentile"], 2),
            "chance": chance,
            "college_type": college_type,
            "autonomous": derive_autonomous(status),
            "minority": derive_minority(status),
            "region": row["region"] or "",
            "district": row["district"] or "",
        })

        if len(results) >= req.limit:
            break

    return {
        "count": len(results),
        "results": results
    }
