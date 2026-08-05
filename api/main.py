"""
College Predictor API — FastAPI backend v3.0
============================================
Database schema:

  cutoffs      – all CAP round cutoff rows (id, stage, category, rank,
                 percentile, college_code, branch_code, branch_name,
                 seat_type)
  colleges     – one row per college (college_code PK, college_name,
                 district, city, home_university, college_type,
                 autonomous, minority, status, website)

All endpoints JOIN the two tables.  No non-existent column is ever queried.

Endpoints
---------
GET  /                   health check
GET  /filters            all dropdown data in one call
GET  /branches           distinct branch names
GET  /college-types      from colleges table
GET  /home-universities  from colleges table
GET  /districts          from colleges table
GET  /autonomous-options static list
POST /predict            prediction engine (supports district + autonomous)
GET  /search             legacy search (backward compatible)
"""

import os
from pathlib import Path
from typing import Optional
import sqlite3

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from typing import List

from api.filters import (
    get_seat_codes,
    CATEGORY_MAP,
    CATEGORY_LABELS,
    SEAT_TYPE_LABELS,
)
from api.branch_groups import expand_branch_groups, get_branch_group_options
from api.special_quota import expand_special_quota, SPECIAL_QUOTA_OPTIONS

# ── App ────────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="MHT CET College Predictor API",
    description="Predicts Safe / Moderate / Reach colleges from official CAP cutoff records (2024–25, 2025–26, 2026–27).",
    version="4.0.0",
)

CORS_ORIGINS = os.getenv("CORS_ORIGINS", "")
if CORS_ORIGINS:
    allow_origins = [origin.strip() for origin in CORS_ORIGINS.split(",") if origin.strip()]
else:
    allow_origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = PROJECT_ROOT / "database" / "college.db"
DB_PATH = Path(os.getenv("DATABASE_PATH", str(DEFAULT_DB_PATH)))


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ── Region options (UI dropdown) ─────────────────────────────────────────────────────────
# Ordered the same way as the CSV (largest first).

REGION_OPTIONS = [
    {"value": "Any",                      "label": "Any Region"},
    {"value": "Pune Region",              "label": "Pune Region"},
    {"value": "Mumbai Region",            "label": "Mumbai Region"},
    {"value": "Nashik Region",            "label": "Nashik Region"},
    {"value": "Nagpur Region",            "label": "Nagpur Region"},
    {"value": "CS Sambhajinagar Region",  "label": "CS Sambhajinagar Region"},
    {"value": "Amravati Region",          "label": "Amravati Region"},
    {"value": "Konkan Region",            "label": "Konkan Region"},
]

# ── College type options (shown in UI dropdown) ───────────────────────────────
# These are the display labels sent as `college_type` in the predict request.
# "Minority Institute" is a special case — it maps to minority='Yes' in the DB.

COLLEGE_TYPE_OPTIONS = [
    {"value": "Any",                   "label": "Any College Type"},
    {"value": "Government",            "label": "Government"},
    {"value": "Government Autonomous", "label": "Government Autonomous"},
    {"value": "Private",               "label": "Private"},
    {"value": "Private Autonomous",    "label": "Private Autonomous"},
    {"value": "Government Aided",      "label": "Government Aided"},
    {"value": "University Department", "label": "University Department"},
    {"value": "Deemed University",     "label": "Deemed University"},
    {"value": "Minority Institute",    "label": "Minority Institute"},
]


# ── Request model ──────────────────────────────────────────────────────────────

class PredictRequest(BaseModel):
    """
    Prediction request.

    category      : reservation category — OPEN | OBC | SC | ST | EWS |
                    SEBC | NT1 | NT2 | NT3 | VJ | TFWS | MI
                    (Defence / PWD / Orphan have moved to special_quota)
    special_quota : None | DEF | PWD | ORPHAN
                    Combined with category to build the actual DB seat codes.
    gender        : Any | Male | Female
                    Male  → excludes all L-prefix categories (Ladies seats)
                    Female → includes all seats
    stage         : I | II | Any
    branches      : list of branch group keys — expanded server-side
    region        : region name or Any
    college_type  : college type value or Any
    """
    method:        str                 = Field(..., pattern="^(percentile|rank)$")
    value:         float               = Field(..., gt=0)
    category:      str                 = Field(...)
    special_quota: Optional[str]       = None   # None | DEF | PWD | ORPHAN
    gender:        str                 = Field(default="Any")
    stage:         str                 = Field(default="I")
    branches:      Optional[List[str]] = None
    branch:        Optional[str]       = None   # legacy compat
    region:        Optional[str]       = None
    college_type:  Optional[str]       = None


# ── Classification thresholds ──────────────────────────────────────────────────

SAFE_MARGIN     =  2.0
MODERATE_MARGIN = -1.0


def _chance(margin: float) -> str:
    """
    Per spec:
      >= +2.0   -> Safe
      >= -1.0   -> Moderate
      <  -1.0   -> Reach
    """
    if margin >= SAFE_MARGIN:
        return "Safe"
    if margin >= MODERATE_MARGIN:
        return "Moderate"
    return "Reach"


# ── Category order for dropdown (reservation only — quota moved to Special Quotas) ──
# DEFENCE, PWD, ORPHAN removed — they are now handled via special_quota field.
# MI kept here as it refers to college type (Minority Institute), not a personal quota.

CATEGORY_ORDER = [
    "OPEN", "OBC", "SEBC", "SC", "ST",
    "EWS", "NT1", "NT2", "NT3", "VJ",
    "TFWS", "MI",
]

# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/")
def health():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM cutoffs")
    total = c.fetchone()[0]
    conn.close()
    return {"status": "running", "records": total, "version": "4.0.0"}


@app.get("/filters")
def get_filters():
    """All dropdown data the frontend needs — single round-trip."""
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        SELECT DISTINCT stage FROM cutoffs
        WHERE stage IS NOT NULL AND stage != ''
        ORDER BY stage
    """)
    raw_stages = [r[0] for r in c.fetchall()]

    # Human-readable labels, newest first (2025-I is the default)
    STAGE_LABELS = {
        "2026-I": "CAP Round I (2026–27)",   # NEW ← default
        "2025-I": "CAP Round I (2025–26)",
        "I":      "CAP Round I (2024–25)",
        "II":     "CAP Round II (2024–25)",
    }
    # Only expose clean, student-facing stages in the dropdown.
    # Sub-stages (I-Non Defence, I-Non PWD, VII) stay in DB for queries but are
    # not shown as selectable options — they are operational, not predictive.
    STAGE_ORDER = ["2026-I", "2025-I", "I", "II"]
    stages = [
        {"value": s, "label": STAGE_LABELS.get(s, f"CAP Round {s}")}
        for s in STAGE_ORDER
        if s in raw_stages
    ]
    # Do NOT append unknown stages — keeps the dropdown clean

    conn.close()

    # Reservation categories only (quota options are in special_quota_options)
    categories = [
        {"value": key, "label": CATEGORY_LABELS.get(key, key)}
        for key in CATEGORY_ORDER
        if key in CATEGORY_MAP
    ]

    gender_options = [
        {"value": "Any",    "label": "Any Gender"},
        {"value": "Male",   "label": "Male"},
        {"value": "Female", "label": "Female"},
    ]

    return {
        "categories":          categories,
        "gender_options":      gender_options,
        "special_quota_options": SPECIAL_QUOTA_OPTIONS,
        "stages":              stages,
        "branch_groups":       get_branch_group_options(),
        "regions":             REGION_OPTIONS,
        "college_types":       COLLEGE_TYPE_OPTIONS,
    }


@app.get("/branches")
def get_branches():
    conn = get_conn()
    c = conn.cursor()
    c.execute("SELECT DISTINCT branch_name FROM cutoffs ORDER BY branch_name")
    data = [r[0] for r in c.fetchall()]
    conn.close()
    return data


@app.get("/regions")
def get_regions():
    """Distinct regions from the colleges table."""
    return REGION_OPTIONS


@app.get("/districts")
def get_districts():
    """Distinct districts from the colleges table."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT DISTINCT district FROM colleges
        WHERE district IS NOT NULL AND district != ''
        ORDER BY district
    """)
    data = [r[0] for r in c.fetchall()]
    conn.close()
    return ["Any", *data]


@app.get("/college-types")
def get_college_types():
    """Distinct college types from the colleges table."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT DISTINCT college_type FROM colleges
        WHERE college_type IS NOT NULL
        ORDER BY college_type
    """)
    data = [r[0] for r in c.fetchall()]
    conn.close()
    return ["Any", *data]


@app.get("/home-universities")
def get_home_universities():
    """Distinct home universities from the colleges table."""
    conn = get_conn()
    c = conn.cursor()
    c.execute("""
        SELECT DISTINCT home_university FROM colleges
        WHERE home_university IS NOT NULL AND home_university != ''
        ORDER BY home_university
    """)
    data = [r[0] for r in c.fetchall()]
    conn.close()
    return ["Any", *data]


@app.get("/autonomous-options")
def get_autonomous_options():
    return ["Any", "Autonomous", "Non-Autonomous"]


@app.post("/predict")
def predict(req: PredictRequest):
    """
    Core prediction engine.

    Flow
    ----
    1. Map friendly category -> DB seat codes
    2. JOIN cutoffs with colleges
    3. Apply filters: seat_type, stage, branch, district, autonomous
    4. Compute margin and classify Safe / Moderate / Reach
    5. Sort: Moderate first -> Safe -> Reach
       Within each group: abs(margin) ascending (closest to user score first)
    6. Return up to 200 results with full college metadata
    """
    # ── Build seat codes ───────────────────────────────────────────────────────
    # When special_quota is set, the codes come from the quota×category mapping.
    # When no special_quota, use the normal reservation category codes.

    if req.special_quota and req.special_quota.upper() not in ("NONE", ""):
        seat_codes = expand_special_quota(req.special_quota, req.category)
        if seat_codes is None:
            # Unknown quota key — fall back to normal category
            seat_codes = get_seat_codes(req.category)
        elif len(seat_codes) == 0:
            # Valid quota+category combo but no data in DB
            return {
                "total": 0, "shown": 0,
                "method": req.method, "value": req.value,
                "category": req.category,
                "special_quota": req.special_quota,
                "results": [],
                "hint": (
                    f"No data found for {req.special_quota} quota "
                    f"with {req.category} category. "
                    "This combination may not exist in the CAP data."
                ),
            }
    else:
        seat_codes = get_seat_codes(req.category)

    if not seat_codes:
        return {
            "total": 0, "shown": 0,
            "method": req.method, "value": req.value,
            "category": req.category, "results": [],
            "hint": f"Unknown category '{req.category}'.",
        }

    placeholders = ",".join("?" * len(seat_codes))
    query = f"""
        SELECT
            c.id, c.college_code, c.branch_code, c.branch_name,
            c.category, c.seat_type, c.stage, c.rank, c.percentile,
            COALESCE(col.college_name, c.college_name) AS college_name,
            col.district, col.city, col.region,
            col.home_university, col.college_type,
            col.autonomous, col.minority,
            COALESCE(col.status, c.status) AS status,
            col.website
        FROM cutoffs c
        LEFT JOIN colleges col ON c.college_code = col.college_code
        WHERE c.category IN ({placeholders})
    """
    params: list = list(seat_codes)

    # Gender filter — Male excludes all L-prefix seat categories (Ladies seats)
    if req.gender and req.gender.lower() == "male":
        query += " AND c.category NOT LIKE 'L%'"

    if req.stage and req.stage.upper() != "ANY":
        query += " AND c.stage = ?"
        params.append(req.stage)

    # Branch filter — prefer new multi-group list over legacy single branch
    if req.branches:
        db_branches = expand_branch_groups(req.branches)
        if db_branches:
            ph_b = ",".join("?" * len(db_branches))
            query += f" AND c.branch_name IN ({ph_b})"
            params.extend(db_branches)
    elif req.branch:
        # Legacy single-branch compatibility
        query += " AND c.branch_name = ?"
        params.append(req.branch)

    if req.region and req.region.lower() not in ("any", ""):
        query += " AND col.region = ?"
        params.append(req.region)

    if req.college_type and req.college_type.lower() not in ("any", ""):
        ct = req.college_type
        if ct == "Minority Institute":
            # Minority status is stored in the minority column, not college_type
            query += " AND col.minority = 'Yes'"
        elif ct == "Government Aided":
            # Matches 'Government Aided' and 'Government Aided Autonomous'
            query += " AND col.college_type LIKE 'Government Aided%'"
        else:
            query += " AND col.college_type = ?"
            params.append(ct)

    conn = get_conn()
    c_cur = conn.cursor()
    c_cur.execute(query, params)
    rows = c_cur.fetchall()
    conn.close()

    if not rows:
        hint = ""
        if req.stage.upper() != "ANY":
            hint = " Try a different CAP Round to include more data."
        return {
            "total": 0, "shown": 0,
            "method": req.method, "value": req.value,
            "category": req.category, "results": [],
            "hint": f"No cutoff data found for these filters.{hint}",
        }

    results: list[dict] = []
    for row in rows:
        cutoff_pct  = row["percentile"]
        cutoff_rank = row["rank"]

        if req.method == "percentile":
            margin = round(req.value - (cutoff_pct or 0), 4)
        else:
            margin = round((cutoff_rank or 0) - req.value, 1)

        results.append({
            # Cutoff data
            "college_code":   row["college_code"],
            "branch_code":    row["branch_code"],
            "branch_name":    row["branch_name"],
            "category":       row["category"],
            "seat_type":      row["seat_type"],
            "stage":          row["stage"],
            "cutoff_rank":    cutoff_rank,
            "cutoff_pct":     cutoff_pct,
            # College metadata (from colleges table)
            "college_name":   row["college_name"],
            "district":       row["district"],
            "city":           row["city"],
            "region":         row["region"],
            "home_university":row["home_university"],
            "college_type":   row["college_type"],
            "autonomous":     row["autonomous"] == "Autonomous",
            "minority":       row["minority"] == "Yes",
            "status":         row["status"],
            "website":        row["website"],
            # Prediction
            "chance":         _chance(margin),
            "margin":         margin,
        })

    # Sort: Moderate -> Safe -> Reach, closest margin first within each group
    GROUP_ORDER = {"Moderate": 0, "Safe": 1, "Reach": 2}
    results.sort(key=lambda r: (GROUP_ORDER[r["chance"]], abs(r["margin"])))

    return {
        "total":    len(results),
        "shown":    min(len(results), 200),
        "method":   req.method,
        "value":    req.value,
        "category": req.category,
        "results":  results[:200],
    }


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    if isinstance(exc, HTTPException):
        raise exc
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error. Please try again later."},
    )


@app.get("/search")
def search(
    percentile: float,
    category:   Optional[str] = None,
    branch:     Optional[str] = None,
    college:    Optional[str] = None,
):
    """Legacy search endpoint — backward compatible."""
    conn = get_conn()
    c = conn.cursor()

    query = """
        SELECT c.*, col.college_name, col.district, col.city,
               col.college_type, col.autonomous, col.home_university
        FROM cutoffs c
        LEFT JOIN colleges col ON c.college_code = col.college_code
        WHERE c.percentile <= ?
    """
    params: list = [percentile]

    if category:
        codes = get_seat_codes(category)
        if codes:
            ph = ",".join("?" * len(codes))
            query += f" AND c.category IN ({ph})"
            params.extend(codes)
    if branch:
        query += " AND c.branch_name = ?"
        params.append(branch)
    if college:
        query += " AND col.college_name LIKE ?"
        params.append(f"%{college}%")

    query += " ORDER BY c.percentile DESC LIMIT 100"
    c.execute(query, params)
    data = [dict(row) for row in c.fetchall()]
    conn.close()
    return data