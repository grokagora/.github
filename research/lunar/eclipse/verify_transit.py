"""Recompute both station-pair rankings from the archived five-minute measurements."""

import argparse
import csv
import gzip
import math
from pathlib import Path
from statistics import StatisticsError, correlation, median

START = {"15": "1971-08-06", "16": "1972-04-22"}
METHODS = ("band", "bit", "energy")
SHIFTS = range(-12, 13)


def load(root, dates):
    data = {}
    counts = {}
    with gzip.open(root / "transit-input.csv.gz", "rt", newline="") as fp:
        rows = csv.reader(fp)
        if next(rows) != [
            "date",
            "site",
            "method",
            "blocks",
            *(f"x{i}" for i in range(144)),
        ]:
            raise ValueError("Unexpected transit input columns")
        for day, site, method, blocks, *cells in rows:
            key = day, site, method
            n = int(blocks)
            if (
                method not in ("band", "energy")
                or key in data
                or len(cells) != 144
                or not 0 <= n <= 2160
            ):
                raise ValueError(f"Bad or duplicate record {key}")
            if counts.setdefault((day, site), n) != n:
                raise ValueError(f"Inconsistent block counts at {day} S{site}")
            values = [float(x) if x else None for x in cells]
            valid = [x for x in values if x is not None]
            if not all(map(math.isfinite, valid)):
                raise ValueError(f"Nonfinite measurement at {key}")
            data[key] = values
            if method == "band":
                cut = median(valid) if valid else 0
                data[day, site, "bit"] = [int(x > cut) if x is not None else None for x in values]
    expected = {(d, s, m) for d in dates for s in ("14", "15", "16") for m in METHODS}
    if set(data) != expected:
        raise ValueError("Station records disagree with full-moon calendar")
    return counts, data


def binary(x, y):
    # The integer contingency table preserves ties between equivalent binary windows.
    n, a, b = len(x), sum(x), sum(y)
    both = sum(i * j for i, j in zip(x, y))
    return (n * both - a * b) / math.sqrt(a * (n - a) * b * (n - b))


def scan(left, right, method, fixed):
    scores = {}
    valid = 72
    for shift in SHIFTS:
        pairs = [
            (left[i], right[i + shift])
            for i in range(36, 108)
            if left[i] is not None and right[i + shift] is not None
        ]
        if len(pairs) < 54:
            return None
        valid = min(valid, len(pairs))
        x, y = zip(*pairs)
        try:
            scores[shift] = binary(x, y) if method == "bit" else correlation(x, y)
        except (StatisticsError, ZeroDivisionError):
            return None
    best = max(SHIFTS, key=scores.get)
    return 5 * best, scores[best], scores[0], scores[fixed], valid


def replay(root):
    with (root / "moons.csv").open(newline="") as fp:
        dates = [
            r["full_moon_ut"][:10]
            for r in csv.DictReader(fp)
            if START["15"] <= r["full_moon_ut"] < "1977-10-01"
        ]
    counts, data = load(root, dates)
    expected = {}
    for site, start in START.items():
        for method in METHODS:
            results = {}
            for day in dates:
                if day < start:
                    continue
                expected[day, site, method] = None
                if min(counts[day, "14"], counts[day, site]) < 1080:
                    continue
                result = scan(
                    data[day, "14", method],
                    data[day, site, method],
                    method,
                    2 if site == "15" else 3,
                )
                if result is not None:
                    results[day] = result
            order = sorted(results, key=lambda d: (-round(results[d][1], 8), d))
            for rank, day in enumerate(order, 1):
                expected[day, site, method] = rank, *results[day]
    return expected


def check(root):
    expected = replay(root)
    total = len(expected)
    with (root / "transit-ranks.csv").open(newline="") as fp:
        rows = csv.reader(fp)
        if next(rows) != [
            "date",
            "site",
            "method",
            "rank",
            "lag",
            "peak",
            "zero",
            "fixed",
            "valid",
        ]:
            raise ValueError("Unexpected ranking columns")
        for day, site, method, *cells in rows:
            key = day, site, method
            if key not in expected or len(cells) != 6:
                raise ValueError(f"Bad or duplicate ranking {key}")
            result = expected.pop(key)
            if result is None:
                if any(cells):
                    raise ValueError(f"Ineligible window scored at {key}")
                continue
            if any(int(cells[i]) != result[i] for i in (0, 1, 5)) or any(
                not math.isclose(float(cells[i]), result[i], rel_tol=0, abs_tol=5.01e-9)
                for i in (2, 3, 4)
            ):
                raise ValueError(f"Ranking mismatch at {key}: got {cells}, expected {result}")
    if expected:
        raise ValueError(f"Missing ranking {next(iter(expected))}")
    print(f"Verified {total} transit rankings and exclusions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path(__file__).parent)
    check(parser.parse_args().directory)
