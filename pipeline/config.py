"""Shared settings for the pipeline."""
from pathlib import Path

UMDIO_URL = "https://api.umd.io/v1"
PLANETTERP_URL = "https://planetterp.com/api/v1"

SEMESTER = "202701"  # Spring 2027 (01 = spring, 08 = fall)
DEPARTMENT = "CMSC"

ROOT_DIR = Path(__file__).resolve().parent.parent
SAMPLES_DIR = ROOT_DIR / "data" / "samples"
RAW_DIR = ROOT_DIR / "data" / "raw"