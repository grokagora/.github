"""Recompute the exploratory three-site spectral ranking from half-hour data."""

import argparse
import csv
import gzip
import math
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

START = datetime(1972, 4, 22)
BEGIN = datetime(1974, 1, 1)
END = datetime(1977, 10, 1)
STEP = timedelta(minutes=30)
STATIONS = ("14", "15", "16")


def contrast(records):
    counts, band = zip(*records)
    central = sum(counts[6:18])
    if min(central, sum(counts) - central) < 1080:
        return None
    inner = [x for x in band[7:17] if x is not None]
    outer = [x for x in band[:6] + band[18:] if x is not None]
    if not inner or not outer:
        return 0.0
    a, b = median(inner), median(outer)
    return (a - b) / (a + b + 1e-8)


def centers(rows, start, end):
    windows = {s: deque(maxlen=24) for s in STATIONS}
    t = start
    while t < end:
        for site, window in windows.items():
            r = next(rows, None)
            if not r or r["station"] != site or datetime.fromisoformat(r["utc"]) != t:
                raise ValueError(f"Expected {t} S{site}")
            n = int(r["blocks"])
            v = float(r["band"]) if r["band"] else None
            if not 0 <= n <= 180 or (
                v is not None and (not math.isfinite(v) or v < 0 or not n)
            ):
                raise ValueError(f"Invalid record at {t} S{site}")
            window.append((n, v))
        t += STEP
        if t >= start + 24 * STEP:
            yield t - 12 * STEP, [contrast(w) for w in windows.values()]
    if next(rows, None) is not None:
        raise ValueError("Extra records")


def verify(directory, name, first, last, minimum, series):
    days = {(first + timedelta(days=i)).date(): [] for i in range((last - first).days)}
    for t, scores in series:
        valid = [s for s in scores if s is not None]
        if len(valid) >= minimum:
            days[t.date()].append((round(min(valid), 8), t, scores))
    best = {d: max(v, key=lambda x: x[0]) for d, v in days.items() if v}
    order = sorted(best, key=lambda d: (-best[d][0], d))
    ranks = {d: i for i, d in enumerate(order, 1)}
    with (directory / f"{name}.csv").open() as fp:
        rows = csv.reader(fp)
        next(rows)
        for (day, slots), row in zip(days.items(), rows, strict=True):
            expected = [str(day), str(len(slots))]
            if slots:
                score, peak, values = best[day]
                expected.extend(
                    [
                        peak.isoformat(timespec="minutes"),
                        f"{score:.8f}",
                        str(ranks[day]),
                    ]
                )
                expected.extend("" if v is None else f"{v:.8f}" for v in values)
            else:
                expected.extend([""] * 6)
            if row != expected:
                raise ValueError(f"Check {name} on {day}")
    print(name, len(best), "days verified", order[:4])


def cost(series, first):
    used = [set() for _ in STATIONS]
    count = hits = 0
    for i, (_, scores) in enumerate(series):
        if None in scores:
            continue
        count += 1
        for j, score in enumerate(scores):
            used[j].update(range(i, i + 24))
            if score < 0.18:
                break
        else:
            hits += 1
    sizes = [len(s) for s in used]
    return [
        str(first.date()),
        *map(str, [count, hits, 3 * sizes[0], *sizes, sum(sizes)]),
    ]


def check(directory, later_only):
    costs = []
    for name, first, last in [("halfhours", BEGIN, END), ("earlier", START, BEGIN)]:
        with gzip.open(directory / f"{name}.csv.gz", "rt") as fp:
            series = list(centers(csv.DictReader(fp), first, last))
        table = "agreement" if first == BEGIN else "background_early"
        verify(directory, table, first, last, 3, series)
        if first == BEGIN:
            verify(directory, "two_sites", first, last, 2, series)
        costs.append(cost(series, first))
        if later_only:
            return
    with (directory / "band_cost.csv").open() as fp:
        rows = csv.reader(fp)
        next(rows)
        if list(rows) != costs:
            raise ValueError("Check spectral evaluation counts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--later-only", action="store_true")
    check(Path(__file__).parent, parser.parse_args().later_only)
