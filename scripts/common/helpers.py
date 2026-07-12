"""
scripts/common/helpers.py
--------------------------
Shared utilities for all round import pipelines.
"""

import re
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH      = PROJECT_ROOT / "database" / "college.db"


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def is_valid_percentile(value: str) -> bool:
    try:
        f = float(value)
        return 0.0 <= f <= 100.0
    except (ValueError, TypeError):
        return False


def is_valid_rank(value: str) -> bool:
    try:
        i = int(value)
        return i > 0
    except (ValueError, TypeError):
        return False


def college_exists(conn: sqlite3.Connection, college_code: int) -> bool:
    c = conn.cursor()
    c.execute("SELECT 1 FROM colleges WHERE college_code = ?", (college_code,))
    return c.fetchone() is not None


def clean_branch_name(name: str) -> str:
    """Normalise whitespace in branch names."""
    return re.sub(r"\s+", " ", name).strip()


def clean_college_name(name: str) -> str:
    return re.sub(r"\s+", " ", name).strip()
