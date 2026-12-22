# Shared by build.py and check_results.py
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read_csv(name):
    with open(ROOT / "data" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
