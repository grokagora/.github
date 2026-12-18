"""Bounds on a common linear readout change during the station checks."""

import csv
from fractions import Fraction
from pathlib import Path

STARTS = (
    ("17:09:47.113", "17:10:41.450"),
    ("17:27:53.849", "17:28:48.185"),
)


def scan(rows, time):
    start = next(i for i, row in enumerate(rows) if row["utc"] == f"1971-08-01T{time}")
    block = rows[start : start + 4]
    if [int(row["slot"]) for row in block] != [27, 28, 29, 30] or any(row["rejection"] for row in block):
        raise ValueError(f"Missing or rejected slot at {time}")
    return tuple(int(row["count"]) for row in block)


def bounds(before, after, margin):
    roof, base, _, cells = before
    new_roof, new_base, _, new_cells = after
    # Each difference can move by twice the per-reading uncertainty.
    upper = Fraction(new_roof - new_base + margin, roof - base - margin)
    lower = Fraction(new_cells - new_roof - margin, cells - roof + margin)
    return upper, lower


if __name__ == "__main__":
    with Path(__file__).with_name("readings.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    for start, visit in STARTS:
        before, after = scan(rows, start), scan(rows, visit)
        print(start, before, visit, after)
        for margin in (1, 2):
            upper, lower = bounds(before, after, margin)
            print(f"±{margin / 2} count per reading, gain ≤ {upper} and ≥ {lower}")
            if upper >= lower:
                raise ValueError("Gain bounds overlap")
