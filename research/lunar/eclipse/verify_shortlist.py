"""Verify the ten-clip energy screen and every offset on the original grid."""

import csv
import gzip
import math
import struct
from collections import Counter
from pathlib import Path
from statistics import StatisticsError, median

from verify_offsets import LAGS, assignments, correlations

HERE = Path(__file__).parent
GROUPS = (
    ("original", "transit-input.csv.gz", 68),
    ("extended", "extra-clips.csv.gz", 256),
    ("phase", "phase-clips.csv.gz", 524),
)


def extend(clips, filename, size):
    with gzip.open(HERE / filename, "rt") as fp:
        rows = csv.reader(fp)
        name = "date" if filename == "transit-input.csv.gz" else "clip"
        if next(rows) != [name, "site", "method", "blocks", *(f"x{i}" for i in range(144))]:
            raise ValueError(f"Unexpected columns in {filename}")
        for label, site, method, blocks, *cells in rows:
            if site not in clips or method != "energy" or (name == "date" and label < "1972-04-22"):
                continue
            n = int(blocks)
            if label in clips[site] or not 0 <= n <= 2160 or len(cells) != 144:
                raise ValueError(f"Bad or duplicate clip {label} S{site}")
            values = [float(v) if v else None for v in cells]
            if any(not math.isfinite(v) for v in values if v is not None):
                raise ValueError(f"Nonfinite measurement at {label} S{site}")
            clips[site][label] = n, values
    if len(clips["14"]) != size or clips["14"].keys() != clips["16"].keys():
        raise ValueError(f"Expected {size} clips per station after {filename}")


def rank(clips):
    scored = {}
    for label, (blocks, values) in clips.items():
        if blocks < 1080:
            continue
        try:
            before, rise, fall, after = (
                median(x for x in values[lo:hi] if x is not None)
                for lo, hi in ((0, 36), (42, 60), (84, 102), (108, 144))
            )
        except StatisticsError:
            continue
        content = struct.pack("<144d", *(math.nan if x is None else x for x in values))
        scored[label] = -min(rise - before, fall - after), content
    return sorted(scored, key=scored.get)


def sweep(selected, targets):
    for lag in LAGS:
        scores = correlations(selected, lag)
        _, mean, pairs = list(assignments(scores, 5))[-1]
        hits = sum(a == b and a in targets for a, b in pairs)
        labels = " ".join(f"{a}/{b}" for a, b in pairs)
        yield lag, mean, sum(map(len, scores.values())), hits, labels


def masks(clips, lag):
    start = 36 + lag // 5
    counts = Counter()
    for blocks, data in clips.values():
        if blocks < 1080:
            continue
        values = data[start : start + 72]
        mask = sum(1 << i for i, x in enumerate(values) if x is not None)
        if mask.bit_count() < 54:
            continue
        # Fewer than 54 copies of any value guarantees positive variance
        # on every intersection large enough for a correlation.
        if max(Counter(v for v in values if v is not None).values()) >= 54:
            raise ValueError("Coverage alone cannot certify nonzero variance")
        counts[mask] += 1
    return counts


def comparisons(clips):
    left = masks(clips["14"], 0)
    counts = {}
    for lag in LAGS:
        right = masks(clips["16"], lag)
        counts[lag] = sum(
            nx * ny
            for x, nx in left.items()
            for y, ny in right.items()
            if (x & y).bit_count() >= 54
        )
    with (HERE / "all-pairs.csv").open() as fp:
        observed = [(int(r["lag"]), int(r["eligible"])) for r in csv.DictReader(fp)]
    if observed != list(counts.items()):
        raise ValueError("All-pairs eligibility counts changed")
    return sum(counts.values())


def compare(name, header, expected):
    with (HERE / name).open() as fp:
        rows = csv.reader(fp)
        if next(rows) != header:
            raise ValueError(f"Unexpected columns in {name}")
        actual = [r for r in rows if header[0] != "start" or r[0] == "0"]
    for row, wanted in zip(actual, expected, strict=True):
        if row != list(map(str, wanted)):
            raise ValueError(f"Check {name}: got {row}, expected {wanted}")
    print(f"Verified {name}, original grid, n={len(expected)}")


def verify():
    with (HERE / "geometry/contacts.csv").open() as fp:
        full = {
            (r["date"], r["station"])
            for r in csv.DictReader(fp)
            if r["deployed"] == "1" and r["full_in_utc"]
        }
    targets = {d for d, s in full if s == "S14" and (d, "S16") in full}
    clips = {"14": {}, "16": {}}
    fields = ["lag", "mean", "eligible", "hits", "pairs"]
    expected, rankings = [], []
    for group, filename, size in GROUPS:
        extend(clips, filename, size)
        selected = {}
        for site, data in clips.items():
            ordered = rank(data)
            if len(ordered) < 10:
                raise ValueError(f"Insufficient eligible clips in {group} S{site}")
            selected[site] = {label: data[label][1] for label in ordered[:10]}
            rankings.extend(
                (group, site, i, label, int(label in targets)) for i, label in enumerate(ordered, 1)
            )
        results = list(sweep(selected, targets))
        winner = max(results, key=lambda row: row[1])
        screened = sum(r[2] for r in results)
        print(group, "winning lag", winner[0], "hits", winner[3], "comparisons", screened)
        for lag, mean, eligible, hits, labels in results:
            row = (lag, f"{mean:.8f}", eligible, hits, labels)
            expected.append((group, *row))
            if group == "phase" and lag == winner[0]:
                compare("shortlist-grid.csv", ["start", *fields], [(0, *row)])
        if group == "phase":
            total = comparisons(clips)
            print(f"Verified {total} eligible comparisons, {screened / total:.4%} retained")
    compare("shortlist.csv", ["group", *fields], expected)
    compare("site-order.csv", ["group", "site", "rank", "clip", "target"], rankings)


if __name__ == "__main__":
    verify()
