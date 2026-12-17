"""Select a short-period representation and temporal contrast on early full moons."""

import argparse
import csv
import json
import time
import warnings
from itertools import product

import numpy as np
from scipy import fft
from scipy.signal.windows import hann

from prepare import BLOCKS, RATE, STATIONS, WIDTH, HERE, grid_path, moons

FREQ = fft.rfftfreq(WIDTH, 1 / RATE)
BANDS = (abs(FREQ - 4) < 0.301) | (abs(FREQ - 8) < 0.301)
TAPER = hann(WIDTH, sym=False).astype("f")
SEGMENTS = 24
DISTANCE = np.abs(np.arange(SEGMENTS) + 0.5 - SEGMENTS / 2)
BASIC = ("band", "energy", "adjacent", "uniform")
POOLS = ("mean", "median", "max")
DURATIONS = ((0, 6), (0, 5), (0, 4), (1, 5), (2, 5), (1, 4))
STATS = ("median", "upper", "tail")


def inputs(part):
    with (HERE / f"{part}_coverage.csv").open() as source:
        coverage = {(r["day"], r["station"]) for r in csv.DictReader(source) if int(r["eligible"])}
    for t, kind in moons(part):
        yield (
            t.date().isoformat(),
            kind,
            {s: np.load(grid_path(t, s)) for s in STATIONS if (str(t.date()), s) in coverage},
        )


def extract(x, name):
    if name == "band":
        y = (x - x.mean(1, keepdims=True)) * TAPER
        return np.sqrt(np.sum(np.abs(fft.rfft(y, axis=1)[:, BANDS]) ** 2, axis=1))
    if name == "energy":
        return np.sqrt(np.mean(np.diff(x, axis=1) ** 2, axis=1))
    # Take two readings from the middle ten-second block of each minute.
    y = x[3::6]
    if name == "uniform":
        return abs(y[:, 0] - x[0::6, 0])
    lag = 1 if name == "adjacent" else int(name)
    return abs(y[:, 0] - y[:, lag])


def summaries(values):
    rows = values.reshape(-1, SEGMENTS, values.shape[-1] // SEGMENTS)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanpercentile(rows, [50, 80, 95], axis=-1, method="linear")


def contrasts(summary, inner, outer):
    shoulder = (DISTANCE >= inner) & (DISTANCE < outer)
    baseline = DISTANCE >= 6
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        high = np.nanmedian(summary[..., shoulder], axis=-1)
        low = np.nanmedian(summary[..., baseline], axis=-1)
    return np.nan_to_num((high - low) / (high + low + 1e-8), nan=0.0)


def aggregate(values, pool):
    if pool == "mean":
        return np.mean(values, axis=-1)
    if pool == "median":
        return np.median(values, axis=-1)
    return np.max(values, axis=-1)


def evaluate(values, truth):
    # Maximize pairwise separation, then the gap to the nearest negative.
    pos, neg = values[..., truth], values[..., ~truth]
    margins = pos[..., None] - neg[..., None, :]
    wins = (margins > 0).sum(axis=(-1, -2)) + 0.5 * (margins == 0).sum(axis=(-1, -2))
    return wins, margins.min(axis=(-1, -2)), margins.mean(axis=(-1, -2))


def train(data):
    labels = np.array([label == "T" for day, label, sites in data if sites])
    blocks = [x for _, _, sites in data for x in sites.values()]
    ends = np.cumsum([len(sites) for _, _, sites in data if sites])
    # Small tensors avoid retaining all 53 Hz traces for the lag search.
    y = np.stack([x[3::6, :107] for x in blocks])
    rules = {}
    for method in (*BASIC, "search"):
        start = time.perf_counter()
        if method == "search":
            names = list(range(2, 107))
            values = np.abs(y[:, :, :1] - y[:, :, 1:])[:, :, 1:].transpose(2, 0, 1)
        else:
            names = [method]
            values = np.array([[extract(x, method) for x in blocks]])
        windows = summaries(values).reshape(len(STATS), len(names), len(blocks), SEGMENTS)
        records = []
        for (a, b), pool in product(DURATIONS, POOLS):
            score = contrasts(windows, a, b)
            dates = np.stack(
                [
                    aggregate(score[..., i:j], pool)
                    for i, j in zip([0, *ends[:-1]], ends, strict=True)
                ],
                axis=-1,
            )
            wins, gap, mean = evaluate(dates, labels)
            for i, j in np.ndindex(wins.shape):
                records.append(
                    dict(
                        input=names[j],
                        stat=STATS[i],
                        inner=a,
                        outer=b,
                        pool=pool,
                        wins=float(wins[i, j]),
                        gap=round(float(gap[i, j]), 8),
                        mean=round(float(mean[i, j]), 8),
                    )
                )
        rules[method] = max(records, key=lambda r: (r["wins"], r["gap"], r["mean"]))
        print(method, len(records), time.perf_counter() - start, rules[method], flush=True)
        yield method, rules[method]


def station_scores(values, spec):
    curves = summaries(values)[STATS.index(spec["stat"])]
    return contrasts(curves, spec["inner"], spec["outer"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    start = time.perf_counter()
    trained = dict(train(list(inputs("train"))))
    print("Elapsed", time.perf_counter() - start)
    file = HERE / "rules.json"
    if args.check:
        if trained != json.loads(file.read_text()):
            raise ValueError("Selected rules changed")
    else:
        file.write_text(json.dumps(trained, indent=2) + "\n")
