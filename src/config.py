"""Shared paths, dates and metric definitions."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
SQL_DIR = ROOT / "sql"
OUTPUT_DIR = ROOT / "outputs"
PBI_DIR = OUTPUT_DIR / "powerbi"
DB_PATH = DATA_DIR / "saas.db"

SEED = 42
N_USERS = 13_000
START_DATE = "2026-01-01"
END_DATE = "2026-10-31"
LAST_SIGNUP = END_DATE
KEY_FEATURE = "automation"
