"""Recompute annual center and peak contrasts from the saved per-exposure contributions."""

import csv
import gzip
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def require_close(value, expected):
    if not math.isclose(value, float(expected), abs_tol=1e-6):
        raise ValueError(f"{value} differs from {expected}")


def score(rows, key):
    valid = [r for r in rows if r[key]]
    norm = sum(float(r["weight"])**2 for r in valid)
    if len(valid) < 52 or norm < 0.8*sum(float(r["weight"])**2 for r in rows):
        raise ValueError("Insufficient data for this score")
    return sum(float(r["weight"])*float(r[key]) for r in valid) / math.sqrt(norm)


def main():
    lookup = {r["expid"]: r for r in read("forecast.csv")}
    values = defaultdict(list)
    with gzip.open(HERE / "contributions.csv.gz", "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            forecast = lookup[row["expid"]]
            require_close(float(row["weight"]), forecast["weight"])
            if row["year"] != forecast["year"]:
                raise ValueError("Exposure assigned to wrong year")
            values[row["year"], int(row["east"]), int(row["north"])].append(row)
    for result in read("summary.csv"):
        year = result["year"]
        if result["outcome"].startswith("inconclusive"):
            print(year, result["outcome"])
            continue
        tracks = [r for r in read("tracks.csv") if r["year"] == year and r["peak"]]
        ids = {i for i in lookup if lookup[i]["year"] == year}
        scores = {}
        for track in tracks:
            shift = (int(track["east"]), int(track["north"]))
            rows = values[year, *shift]
            if len(rows) != 64 or {r["expid"] for r in rows} != ids:
                raise ValueError("Exposure set changed")
            scores[shift] = [score(rows, key) for key in ("center", "peak")]
        controls = [pair[0] for shift, pair in scores.items() if shift != (0, 0)]
        center = median(controls)
        scale = 1.4826 * median([abs(c-center) for c in controls])
        require_close(center, result["median"])
        require_close(scale, result["scatter"])
        for track in tracks:
            shift = (int(track["east"]), int(track["north"]))
            for key, value in zip(("center", "peak"), scores[shift], strict=True):
                require_close((value-center)/scale, track[key])
        target = scores[0, 0][1]
        higher = sum(v[1] >= target for k, v in scores.items() if k != (0, 0))
        require_close(higher, result["controls_at_least"])
        require_close((target-center)/scale, result["peak"])
        print(year, "verified", len(tracks), "tracks")


if __name__ == "__main__":
    main()
