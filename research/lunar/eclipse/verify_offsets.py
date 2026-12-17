"""Replay the unshifted five-minute grid with an independent matching algorithm."""

import csv
import gzip
import math
from pathlib import Path
from statistics import StatisticsError, correlation, fmean, pstdev

HERE = Path(__file__).parent
LAGS = range(-60, 61, 5)


def inputs():
    data = {method: {"14": {}, "16": {}} for method in ("band", "compact", "energy")}
    seen = set()
    with gzip.open(HERE / "transit-input.csv.gz", "rt") as fp:
        for r in csv.DictReader(fp):
            day, site, method = r["date"], r["site"], r["method"]
            if day < "1972-04-22" or site not in ("14", "16"):
                continue
            key = day, site, method
            blocks = int(r["blocks"])
            if key in seen or method not in ("band", "energy") or not 0 <= blocks <= 2160:
                raise ValueError(f"Unexpected clip {key}")
            seen.add(key)
            if blocks < 1080:
                continue
            values = [float(r[f"x{i}"]) if r[f"x{i}"] else None for i in range(144)]
            if any(not math.isfinite(v) for v in values if v is not None):
                raise ValueError(f"Nonfinite measurement at {key}")
            data[method][site][day] = values
            if method == "band":
                valid = [v for v in values if v is not None]
                if not valid:
                    continue
                mean, scale = fmean(valid), pstdev(valid) or 1
                data["compact"][site][day] = [
                    None if v is None else min(15, max(1, 8 + round((v - mean) / scale * 3)))
                    for v in values
                ]
    with (HERE / "moons.csv").open() as fp:
        dates = [
            r["full_moon_ut"][:10]
            for r in csv.DictReader(fp)
            if "1972-04-22" <= r["full_moon_ut"] < "1977-10-01"
        ]
    if seen != {(d, s, m) for d in dates for s in ("14", "16") for m in ("band", "energy")}:
        raise ValueError("Incomplete station calendar")
    return data


def correlations(signals, lag):
    start = 36 + lag // 5
    edges = {}
    for a, xs in signals["14"].items():
        for b, ys in signals["16"].items():
            pairs = [
                (x, y)
                for x, y in zip(xs[36:108], ys[start : start + 72])
                if x is not None and y is not None
            ]
            if len(pairs) < 54:
                continue
            try:
                score = correlation(*zip(*pairs))
            except StatisticsError:
                continue
            edges.setdefault(a, {})[b] = score
    return edges


def assignments(edges, limit):
    # From an optimal k-matching, the best alternating path to a free right
    # vertex gives an optimal (k+1)-matching. A path can undo at most k edges.
    mates = {}
    for count in range(1, limit + 1):
        active = {a: (0, []) for a in edges if a not in mates.values()}
        best, path = -math.inf, []
        for _ in range(count):
            following = {}
            for a, (gain, steps) in active.items():
                for b, weight in edges[a].items():
                    value = gain + weight
                    if b not in mates:
                        if value > best:
                            best, path = value, steps + [(b, a)]
                        continue
                    displaced = mates[b]
                    if displaced == a:
                        continue
                    value -= edges[displaced][b]
                    if displaced not in following or value > following[displaced][0]:
                        following[displaced] = value, steps + [(b, a)]
            active = following
        mates.update(path)
        if len(set(mates.values())) != count or len(mates) != count:
            raise ValueError(f"No valid matching of size {count}")
        pairs = sorted((a, b) for b, a in mates.items())
        yield count, fmean(edges[a][b] for a, b in pairs), pairs


def check_rows(name, expected):
    with (HERE / name).open() as fp:
        actual = [r for r in csv.DictReader(fp) if r["start"] == "0"]
    if len(actual) != len(expected):
        raise ValueError(f"Wrong number of original-grid rows in {name}")
    for given, row in zip(actual, expected):
        if given != row:
            raise ValueError(f"Check {name}: got {given}, expected {row}")
    print(f"Verified {len(expected)} original-grid rows in {name}")


def check():
    with (HERE / "geometry/contacts.csv").open() as fp:
        full = {
            (r["date"], r["station"])
            for r in csv.DictReader(fp)
            if r["deployed"] == "1" and r["full_in_utc"]
        }
    targets = {d for d, s in full if s == "S14" and (d, "S16") in full}
    offsets, winners = [], []
    for method, signals in inputs().items():
        counts = range(1, 11) if method == "band" else [5]
        best = {}
        for lag in LAGS:
            edges = correlations(signals, lag)
            eligible = sum(map(len, edges.values()))
            for count, mean, pairs in assignments(edges, max(counts)):
                if count not in counts:
                    continue
                row = {
                    "start": "0",
                    "method": method,
                    "lag": str(lag),
                    "mean": f"{mean:.8f}",
                    "eligible": str(eligible),
                    "hits": str(sum(a == b and a in targets for a, b in pairs)),
                    "pairs": " ".join(f"{a}/{b}" for a, b in pairs),
                }
                if count == 5:
                    offsets.append(row)
                if count not in best or mean > best[count][0]:
                    best[count] = mean, dict(row, count=str(count))
        winners.extend(best[k][1] for k in counts)
    check_rows("offsets.csv", offsets)
    check_rows("pairings.csv", winners)


if __name__ == "__main__":
    check()
