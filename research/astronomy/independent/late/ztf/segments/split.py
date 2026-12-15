"""Fix chronological ZTF halves using forecast metadata alone."""

import csv
import io
import sys
from itertools import combinations
from math import cos, radians, hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 210


def offset(a, b):
    ra1, dec1 = float(a["ra"]), float(a["dec"])
    ra2, dec2 = float(b["ra"]), float(b["dec"])
    return ((ra2 - ra1) * 3600 * cos(radians((dec1 + dec2) / 2)), (dec2 - dec1) * 3600)


def weight(row):
    return float(row["weight"]) ** 2


def night(row):
    return int(float(row["mjd_mid"]))


def split():
    with (HERE.parent / "forecast.csv").open() as stream:
        images = list(csv.DictReader(stream))
    for year in sorted({r["year"] for r in images}):
        rows = sorted([r for r in images if r["year"] == year], key=lambda r: float(r["mjd_mid"]))
        total = sum(map(weight, rows))
        cuts = [i for i in range(1, len(rows)) if night(rows[i-1]) != night(rows[i])]
        stop = min(cuts, key=lambda i: abs(sum(map(weight, rows[:i])) - total/2))
        for i, row in enumerate(rows):
            row["group"] = year + ("a" if i < stop else "b")
    omitted = set()
    for a, b in combinations(images, 2):
        if a["group"] != b["group"] and hypot(*offset(a, b)) < LIMIT:
            omitted.update((night(a), night(b)))
    return images, omitted


def save():
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(["group", "date", "expid", "status"])
    images, omit = split()
    for r in images:
        table.writerow([r["group"], r["stamp"][:8], r["expid"],
                        "overlap" if night(r) in omit else "keep"])
    return stream.getvalue()


if __name__ == "__main__":
    text = save()
    if "--check" in sys.argv and text != (HERE / "groups.csv").read_text():
        raise SystemExit("Segment selection changed")
    print(text, end="")
