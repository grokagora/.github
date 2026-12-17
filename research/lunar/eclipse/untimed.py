"""Find one common offset and a fixed number of disjoint matches."""

import argparse
import time
import warnings
from statistics import median

import numpy as np

from clip_match import solve
from transit import SHIFTS, START, geometry, load, save

METHODS = ("band", "compact", "energy")
SITES = ("14", "16")


def grids():
    from learn import extract, grid_path, moons
    from transit_input import summarize

    shifted = [{} for _ in range(5)]
    for part in ("train", "test"):
        for t, _ in moons(part):
            day = t.date().isoformat()
            if day < START["16"]:
                continue
            for site in SITES:
                blocks = np.load(grid_path(t, site))
                count = np.isfinite(blocks[1080:3240, 0]).sum()
                for method in ("band", "energy"):
                    raw = extract(blocks, method)
                    for minute, table in enumerate(shifted):
                        offset = minute * 6
                        bins = summarize(
                            np.pad(raw[offset:], (0, offset), constant_values=np.nan)
                        )
                        table.setdefault(day, {})[site, method] = count, bins
    return shifted


def quantize(values):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(values, axis=1, keepdims=True)
        scale = np.nanstd(values, axis=1, keepdims=True)
    z = (values - mean) / np.where(scale > 0, scale, 1)
    return np.clip(np.rint(z * 3) + 8, 1, 15)


def prepare(data, site, method):
    source = {"compact": "band", "compact_energy": "energy"}.get(method, method)
    rows = [(day, x[site, source]) for day, x in data.items() if day >= START["16"]]
    days = np.array([day for day, _ in rows])
    counts = np.array([n for _, (n, _) in rows])
    values = np.array([x for _, (_, x) in rows], dtype=float)
    if method in ("compact", "compact_energy"):
        values = quantize(values)
    order = sorted(range(len(values)), key=lambda i: values[i].astype("<f8").tobytes())
    return days[order], counts[order], values[order]


def window(clip, delay):
    _, counts, values = clip
    start = 36 + delay // 5
    x = values[:, start : start + 72]
    valid = np.isfinite(x).astype(float)
    eligible = (valid.sum(axis=1) >= 54) & (counts >= 1080)
    return np.flatnonzero(eligible), np.nan_to_num(x[eligible]), valid[eligible]


def correlations(a, b):
    # Compute sums on each pair's intersection. Gaps are excluded from both means.
    _, x, u = a
    _, y, v = b
    n = u @ v.T
    sx, sy = x @ v.T, u @ y.T
    xx = n * ((x * x) @ v.T) - sx * sx
    yy = n * (u @ (y * y).T) - sy * sy
    valid = (n >= 54) & (xx > 0) & (yy > 0)
    out = np.full(n.shape, -np.inf)
    out[valid] = (n * (x @ y.T) - sx * sy)[valid] / np.sqrt((xx * yy)[valid])
    return out


def sweep(clips, count=5):
    left = window(clips[0], 0)
    for lag in SHIFTS:
        right = window(clips[1], lag)
        scores = correlations(left, right)
        mean, pairs = solve(scores, count)
        edges = [
            (int(left[0][i]), int(right[0][j]), float(scores[i, j])) for i, j in pairs
        ]
        yield lag, mean, edges, int(np.isfinite(scores).sum())


def evaluate(clips, results, targets):
    for lag, mean, pairs, n in results:
        dates = sorted((clips[0][0][i], clips[1][0][j]) for i, j, _ in pairs)
        hits = sum(bool(a == b and a in targets) for a, b in dates)
        yield lag, f"{mean:.8f}", n, hits, " ".join(f"{a}/{b}" for a, b in dates)


def experiment(tables, check):
    targets = {d for d, s in geometry() if s == "16"}
    by_offset = []
    winners = []
    for minute, data in enumerate(tables):
        for method in METHODS:
            clips = [prepare(data, site, method) for site in SITES]
            counts = range(1, 11) if minute == 0 and method == "band" else [5]
            for count in counts:
                results = list(sweep(clips, count))
                rows = list(evaluate(clips, results, targets))
                choice = max(range(len(results)), key=lambda i: results[i][1])
                winners.append([minute, method, count, *rows[choice]])
                if count == 5:
                    by_offset.extend([minute, method, *r] for r in rows)
                print(*winners[-1][:-1])
    fields = ["lag", "mean", "eligible", "hits", "pairs"]
    save("offsets.csv", ["start", "method", *fields], by_offset, check)
    save("pairings.csv", ["start", "method", "count", *fields], winners, check)


def pack(clips, compact):
    out = bytearray()
    for _, counts, array in clips:
        out.extend(counts.astype("<u2").tobytes())
        if compact:
            q = np.nan_to_num(array).astype(np.uint8)
            out.extend((q[:, ::2] * 16 + q[:, 1::2]).tobytes())
        else:
            out.extend(np.packbits(np.isfinite(array)).tobytes())
            out.extend(np.nan_to_num(array).astype("<f4").tobytes())
    return out


def bench(data):
    cases = {m: [prepare(data, s, m) for s in SITES] for m in METHODS}
    times = {m: [] for m in METHODS}
    for i in range(12):
        for m in METHODS[i % 3 :] + METHODS[: i % 3]:
            start = time.perf_counter_ns()
            list(sweep(cases[m]))
            times[m].append(time.perf_counter_ns() - start)
    for m, ns in times.items():
        print(m, len(pack(cases[m], m == "compact")), median(ns) / 1e6, ns)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--time", action="store_true")
    args = parser.parse_args()
    base = load()
    tables = grids()
    for m in METHODS:
        for site in SITES:
            for a, b in zip(prepare(base, site, m), prepare(tables[0], site, m)):
                np.testing.assert_array_equal(a, b)
    experiment(tables, args.check)
    if args.time:
        bench(base)
