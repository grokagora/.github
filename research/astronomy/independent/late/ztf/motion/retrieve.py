"""Retrieve both disjoint batches in sequence, sharing the verified ZTF cache."""

import csv
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    fetch_all = runpy.run_path(str(HERE.parent / "fetch.py"))["fetch_all"]
    with (HERE / "manifest.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    for early in (True, False):
        fetch_all([r for r in rows if (r["year"] <= "2023") == early])
