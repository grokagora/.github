"""Rank every UTC day using the six fixed 12-hour readers."""

import argparse
import csv
import gzip
import warnings
from datetime import timedelta

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from continuous_bins import HEADER, METHODS, RULES
from continuous_fetch import BEGIN, END, HERE
from learn import contrasts
from rank import save


def load():
    with gzip.open(HERE / "halfhours.csv.gz", "rt") as fp:
        rows = csv.reader(fp)
        if tuple(next(rows)) != HEADER:
            raise ValueError("Unexpected half-hour columns")
        data = np.array([[float(x) if x else np.nan for x in r[2:]] for r in rows])
    return data.reshape((END - BEGIN).days * 48, 3, -1)


def scan(data):
    windows = sliding_window_view(data, 24, axis=0)
    coverage = windows[:, :, 0]
    inside = coverage[:, :, 6:18].sum(axis=2)
    good = (inside >= 1080) & (coverage.sum(axis=2) - inside >= 1080)
    eligible = good.sum(axis=1) >= 2
    for i, method in enumerate(METHODS, 1):
        spec = RULES[method]
        scores = contrasts(windows[:, :, i], spec["inner"], spec["outer"])
        scores[~good] = np.nan
        pool = np.nanmean if spec["pool"] == "mean" else np.nanmedian
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            daily = pool(scores, axis=1)
        daily[~eligible] = np.nan
        yield method, daily


def peaks(data):
    for method, scores in scan(data):
        rows = []
        # The first and last six hours are context only. The last center is inclusive.
        matrix = np.pad(scores, (12, 11), constant_values=np.nan).reshape(-1, 48)
        for i, series in enumerate(matrix):
            start = BEGIN + timedelta(days=i)
            slots = np.flatnonzero(np.isfinite(series))
            if not len(slots):
                rows.append([start.date(), method, 0, "", "", ""])
                continue
            candidates = [(round(float(series[j]), 8), -int(j)) for j in slots]
            score, index = max(candidates)
            peak = start - timedelta(minutes=30 * index)
            rows.append(
                [
                    start.date(),
                    method,
                    len(slots),
                    peak.isoformat(timespec="minutes"),
                    f"{score:.8f}",
                    "",
                ]
            )
        order = sorted((r for r in rows if r[2]), key=lambda r: (-float(r[4]), r[0]))
        for rank, row in enumerate(order, 1):
            row[-1] = rank
        yield from rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("days", ("day", "method", "eligible", "peak", "score", "rank"), peaks(load()), args.check)
