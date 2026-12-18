"""Use the published work intervals to compare core recovery, disassembly and counting."""

import argparse
import csv
import sys
from itertools import pairwise

import numpy as np
from motion import HERE, stamp, table
from pause import scan
from pulls_check import seismic, series
from voice import utc

STAGES = ("elbows", "shoulders", "grip", "break", "resume", "last")
EDGES = [utc(t) for t in ("0926", "1432", "1553", "1622", "1702", "1745", "1805")]
TASKS = {
    "recovery": [("0707", "1757")],
    "disassembly": [("1757", "3642")],
    "both": [("1757", "2143"), ("2835", "3642")],
}


def windows(t, y, intervals):
    starts = np.concatenate([np.arange(a, b - 9, 10) for a, b in intervals])
    scores, _ = scan(t, y, starts, 10, 0.8)
    kept = scores[np.isfinite(scores)]
    return [len(scores), len(kept), *np.round(np.percentile(kept, [10, 50, 90]), 4)]


def compare(times, counts, scores, width, inside):
    wins, pairs = [], []
    for name, (start, stop) in zip(STAGES, pairwise(EDGES), strict=True):
        use = (times >= start) & (times < stop) & np.isfinite(scores)
        if inside:
            use &= times + width <= stop
        a, b = scores[use & counts], scores[use & ~counts]
        diff = a[:, None] - b
        wins.append(np.sum((diff > 0) + 0.5 * (diff == 0)))
        pairs.append(diff.size)
        yield [
            name,
            len(a),
            len(b),
            wins[-1],
            pairs[-1],
            round(wins[-1] / diff.size, 5) if diff.size else "",
        ]
    total, n = sum(wins), sum(pairs)
    yield ["all", "", "", total, n, round(total / n, 5)]
    for name, w, k in zip(STAGES, wins, pairs, strict=True):
        if k:
            yield ["omit_" + name, "", "", total - w, n - k, round((total - w) / (n - k), 5)]


def main(check):
    sys.path.insert(0, str(HERE.parents[1]))
    with (HERE.parent / "ignitions.csv").open() as fp:
        source = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    with (HERE / "voice.csv").open() as fp:
        calls = list(csv.DictReader(fp))
    times = np.array([utc(r["get"][4:].replace(":", "")) for r in calls])
    counts = np.array([r["counting"] == "1" for r in calls])
    stop = utc("3642")
    t, values = seismic(source, stop)
    _, sp, lp = series(source, stop)
    tasks = {key: [(utc(a), utc(b)) for a, b in intervals] for key, intervals in TASKS.items()}
    tasks.update({k: [ab] for k, ab in zip(STAGES, pairwise(EDGES), strict=True)})
    work, results = [], []
    for metric, raw in [("SP", sp), ("LP", lp)]:
        rails = ((raw == 0) | (raw == 1023)).reshape(len(t), -1).any(1)
        for trim in (0, 1):
            y = np.where(rails, np.nan, values[metric]) if trim else values[metric]
            for name, intervals in tasks.items():
                bounds = " ".join(f"{stamp(a)}-{stamp(b)}" for a, b in intervals)
                work.append([metric, trim, name, bounds, *windows(t, y, intervals)])
            for width in (10, 5):
                scores, _ = scan(t, y, times, width, 0.8)
                for inside in (0, 1):
                    for row in compare(times, counts, scores, width, inside):
                        results.append([metric, trim, width, inside, *row])
    table(work, "stages.csv", "metric trim task intervals_utc total kept p10 median p90", check)
    table(
        results,
        "stages_pairs.csv",
        "metric trim seconds inside stage count other wins pairs fraction",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
