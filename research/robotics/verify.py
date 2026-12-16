"""Recompute the matched clearance comparison from the published height groups."""
import csv
from decimal import Decimal
from pathlib import Path


def check():
    root = Path(__file__).parent
    with (root / "clearance.csv").open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 12 or len({Decimal(row["height_cm"]) for row in rows}) != 12:
        raise ValueError("Expected 12 different heights")

    for row in rows:
        if int(row["cases"]) != 6 or int(row["within_target_runs"]) != 18:
            raise ValueError("Expected three placements per layout and all runs within tolerance")
        fixed, local, tree = (int(row[key + "_contacts"]) for key in ("fixed", "local", "tree"))
        missed = 6 - int(row["jointly_clean"])
        if fixed or min(local, tree) < 0 or not max(local, tree) <= missed <= min(6, local + tree):
            raise ValueError(f'Inconsistent paired counts at {row["height_cm"]} cm')

    shared = sum(int(row["jointly_clean"]) for row in rows)
    report = (root / "README.md").read_text(encoding="utf-8")
    if shared != 61 or f"same {shared} clean placements" not in report:
        raise ValueError("Check the denominator for paired distances")
    for key, name in (("fixed", "Fixed margin"), ("local", "Two nearest heights in the same layout"),
                      ("tree", "Learned decision tree")):
        contacts = sum(int(row[key + "_contacts"]) for row in rows)
        distance = sum(Decimal(row[key + "_total_cm"]) for row in rows) / shared
        line = f"| {name} | {72 - contacts}/72 | {contacts} | {distance:.3f} cm |"
        if line not in report:
            raise ValueError(f"Missing result {line}")
    print("Verified 216 runs and distances on 61 matched placements")


if __name__ == "__main__":
    check()
