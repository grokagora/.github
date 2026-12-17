"""Recover five disjoint pairs of full-moon clips without their dates."""

import argparse
import warnings

import numpy as np
from scipy.optimize import linear_sum_assignment

from transit import START, geometry, load, save

COUNT = 5
FIELDS = (
    "minutes",
    "offset",
    "signal",
    "left",
    "right",
    "eligible",
    "mean",
    "next",
    "hits",
    "pairs",
    "alternative",
)


def clips(data, site, width, offset, signal):
    window = 360 // width
    start = window // 2 + offset // width
    result = []
    for day, channels in data.items():
        if day < START["16"]:
            continue
        count, values = channels[site, "bit" if signal == "bit" else "band"]
        if count < 1080:
            continue
        clip = np.array(values[start : start + window], dtype=float)
        if signal == "raw":
            # Round-trip the logged medians to their original float32 precision.
            clip = np.exp(clip).astype("f").astype(float)
        if np.isfinite(clip).sum() >= 0.75 * window:
            result.append((day, clip))
    # Order each collection by content so array positions cannot pair the dates.
    return sorted(result, key=lambda row: row[1].astype("<f8").tobytes())


def correlations(a, b):
    scores = np.full((len(a), len(b)), -np.inf)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            good = np.isfinite(x) & np.isfinite(y)
            if good.sum() < 0.75 * len(x):
                continue
            p, q = x[good], y[good]
            if np.ptp(p) and np.ptp(q):
                scores[i, j] = np.corrcoef(p, q)[0, 1]
    return scores


def solve(scores, count=COUNT):
    # Each dummy absorbs a single unmatched clip. Forbid dummy-to-dummy assignments.
    m, n = scores.shape
    expanded = np.zeros((m + n - count, m + n - count))
    expanded[:m, :n] = scores
    expanded[m:, n:] = -np.inf
    rows, cols = linear_sum_assignment(expanded, maximize=True)
    chosen = [(i, j) for i, j in zip(rows, cols) if i < m and j < n]
    if len(chosen) != count:
        raise ValueError("Wrong number of pairs")
    return sum(scores[ij] for ij in chosen) / count, chosen


def match(data, targets, width, offset, signal):
    left = clips(data, "14", width, 0, signal)
    right = clips(data, "16", width, offset, signal)
    scores = correlations([x for _, x in left], [y for _, y in right])
    best, chosen = solve(scores)
    # Any different solution omits at least one of the selected edges.
    alternatives = []
    for edge in chosen:
        masked = scores.copy()
        masked[edge] = -np.inf
        alternatives.append(solve(masked))
    runner_up, other = max(alternatives)

    def labels(pairs):
        return " ".join(sorted(f"{left[i][0]}/{right[j][0]}" for i, j in pairs))

    hits = sum(left[i][0] == right[j][0] and left[i][0] in targets for i, j in chosen)
    return (
        width,
        offset,
        signal,
        len(left),
        len(right),
        np.isfinite(scores).sum(),
        f"{best:.8f}",
        f"{runner_up:.8f}",
        hits,
        labels(chosen),
        labels(other),
    )


def widths(reference, targets):
    from learn import extract, grid_path, moons

    tables = {width: {} for width in (1, 3, 15)}
    for part in ("train", "test"):
        for t, _ in moons(part):
            day = t.date().isoformat()
            if day < START["16"]:
                continue
            for site in ("14", "16"):
                x = extract(np.load(grid_path(t, site)), "band")
                count = np.isfinite(x[1080:3240]).sum()
                for width in (1, 3, 5, 15):
                    with warnings.catch_warnings():
                        warnings.filterwarnings("ignore", "All-NaN slice")
                        medians = np.nanmedian(x.reshape(-1, width * 6), axis=1)
                    if width == 5:
                        expected, values = reference[day][site, "band"]
                        restored = np.exp(np.array(values, dtype=float)).astype("f")
                        if count != expected or not np.array_equal(
                            medians, restored, equal_nan=True
                        ):
                            raise ValueError(f"Check five-minute data at {day} S{site}")
                        continue
                    logs = np.log(
                        medians.astype(float),
                        where=medians > 0,
                        out=np.full(len(medians), np.nan),
                    )
                    tables[width].setdefault(day, {})[site, "band"] = count, logs
    for width, table in tables.items():
        print(*match(table, targets, width, 15, "log"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--widths",
        action="store_true",
        help="Also test raw clip summaries at other widths",
    )
    args = parser.parse_args()
    data = load()
    targets = {day for day, site in geometry() if site == "16"}
    tests = [(d, "log") for d in (-15, 0, 5, 10, 15, 20, 25)] + [
        (15, "raw"),
        (15, "bit"),
    ]
    rows = [match(data, targets, 5, d, signal) for d, signal in tests]
    save("clip_match.csv", FIELDS, rows, args.check)
    if args.widths:
        widths(data, targets)
