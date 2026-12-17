"""Exploratory grid shifts and full-input baselines on the three-day recordings."""

import argparse
import json
import warnings
from datetime import timedelta

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from learn import HERE, STATS, aggregate, contrasts, extract
from prepare import moons
from rank import save
from wide import METHODS, begin, offsets, prepare, times


def trial(data, rules, method, starts):
    rule = rules[method]
    sparse = method in METHODS
    size = 30 if sparse else 180
    values = np.stack([extract(x, rule["input"]) for x in data])
    valid = np.stack([np.isfinite(x[:, 0]) for x in data])
    for minute in starts:
        # Keep equal exposure for all offsets when shifting the grid.
        n = 143 if len(starts) > 1 else 144
        view = valid[:, minute * 6 : minute * 6 + n * 180].reshape(3, n, 180)
        counts = sliding_window_view(view.sum(axis=-1), 24, axis=1)
        inner = counts[:, :, 6:18].sum(axis=-1)
        good = (inner >= 1080) & (counts.sum(axis=-1) - inner >= 1080)
        first = minute if sparse else minute * 6
        blocks = values[:, first : first + n * size].reshape(3, n, size)
        q = [50, 80, 95][STATS.index(rule["stat"])]
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", message="All-NaN slice encountered")
            bins = np.nanpercentile(blocks, q, axis=-1)
        scores = contrasts(sliding_window_view(bins, 24, axis=1), rule["inner"], rule["outer"])
        peaks = [
            (round(float(aggregate(scores[mask, i], rule["pool"])), 8), -i)
            for i, mask in enumerate(good.T)
            if mask.sum() >= 2
        ]
        value, slot = max(peaks, default=(-2, 0))
        yield minute, -slot, value


def run():
    rules = json.loads((HERE / "rules.json").read_text())
    target = times()
    for t, kind in moons("test"):
        day = t.date().isoformat()
        data = prepare(t)
        for name in ("search", "adjacent", "band", "energy"):
            starts = range(30) if name in METHODS else [0]
            for minute, slot, score in trial(data, rules, name, starts):
                center = begin(t) + timedelta(minutes=minute + 360 + 30 * slot)
                yield (
                    name,
                    minute,
                    day,
                    kind,
                    slot,
                    f"{score:.8f}",
                    offsets(center, target.get(day)),
                )
        del data
        print(day, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save(
        "stress", ("method", "offset", "day", "kind", "slot", "score", "error_s"), run(), args.check
    )
