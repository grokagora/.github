"""Vary only the pair spacing in the three-day search after scoring."""

import argparse
import csv
import hashlib
import warnings
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from learn import HERE
from rank import save
from wide import prepare
from wide_fetch import begin, path

LAGS = range(1, 107)
DATES = ("1974-11-29", "1975-05-25", "1975-11-18", "1974-06-04")


def station(x):
    usable = np.isfinite(x[:, 0]).reshape(144, 180).sum(axis=1)
    windows = sliding_window_view(usable, 24)
    inner = windows[:, 6:18].sum(axis=1)
    valid = (inner >= 1080) & (windows.sum(axis=1) - inner >= 1080)

    raw = x[3::6, :107].astype(np.float64).reshape(144, 30, 107)
    # A missing ten-second block affects all candidate lags identically.
    samples = np.abs(raw[:, :, :1] - raw[:, :, 1:])
    samples.sort(axis=1)
    count = np.isfinite(samples[:, :, 0]).sum(axis=1)
    position = np.maximum(0, count - 1) * 0.8
    low, high = np.floor(position).astype(int), np.ceil(position).astype(int)
    fraction = (position - low)[:, None]
    a = samples[np.arange(144), low]
    b = samples[np.arange(144), high]
    bins = a + fraction * (b - a)
    views = sliding_window_view(bins, 24, axis=0)
    wings = np.nanmedian(views[:, :, [7, 8, 9, 14, 15, 16]], axis=2)
    outer = np.nanmedian(views[:, :, [*range(6), *range(18, 24)]], axis=2)
    contrast = np.nan_to_num((wings - outer) / (wings + outer + 1e-8), nan=0.0)
    contrast[~valid] = np.nan
    return contrast


def sweep(task):
    time, digest = task
    with path(time).open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != digest:
            raise ValueError(f"Archive differs at {time.date()}")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="All-NaN slice encountered")
        sites = np.stack([station(x) for x in prepare(time)])
        scores = np.nanmedian(sites, axis=0)
    scores[np.isfinite(sites).sum(axis=0) < 2] = -2
    original = [f"{v:.8f}" for v in scores[:, 50]]
    rounded = np.round(scores, 8)
    peaks = np.argmax(rounded, axis=0)
    return original, [(int(i), rounded[i, j]) for j, i in enumerate(peaks)]


def main(check):
    with (HERE / "moons.csv").open() as fp:
        dates = [
            datetime.fromisoformat(r["full_moon_ut"])
            for r in csv.DictReader(fp)
            if r["full_moon_ut"] >= "1974"
        ]
    hashes = {
        name: digest
        for digest, name in (s.split() for s in (HERE / "wide.sha256").read_text().splitlines())
    }
    tasks = [(t, hashes[path(t).name]) for t in dates]
    if len(tasks) != 47:
        raise ValueError("Expected 47 late clips")
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(sweep, tasks))

    with (HERE / "sweep.csv").open() as fp:
        expected = {
            (r["day"], int(r["slot"])): r["score"]
            for r in csv.DictReader(fp)
            if r["method"] == "search"
        }
    observed = {
        (str(t.date()), i): v
        for t, (scores, _) in zip(dates, results, strict=True)
        for i, v in enumerate(scores)
    }
    if observed != expected:
        raise ValueError(
            f"Lag 51 discrepancies {[(k, v, expected[k]) for k, v in observed.items() if expected[k] != v][:8]}"
        )
    with (HERE / "moons.csv").open() as fp:
        maxima = {
            r["full_moon_ut"][:10]: datetime.fromisoformat(r["maximum"])
            for r in csv.DictReader(fp)
            if r["maximum"]
        }
    with (HERE / "wide.csv").open() as fp:
        original = {
            r["day"]: (int(r["rank"]), int(r["slot"]), r["score"])
            for r in csv.DictReader(fp)
            if r["method"] == "search"
        }
    rows = []
    header = [
        "lag",
        *("rank_" + x for x in DATES),
        *("error_s_" + x for x in DATES),
        "total_in_three",
        "all_four_in_five",
        "within_half_hour",
    ]
    for j, lag in enumerate(LAGS):
        by_date = [(t, *result[1][j]) for t, result in zip(dates, results, strict=True)]
        by_date.sort(key=lambda t: (-t[2], t[0]))
        ranking = {
            str(t.date()): (i, slot, f"{score:.8f}")
            for i, (t, slot, score) in enumerate(by_date, 1)
        }
        if lag == 51 and ranking != original:
            raise ValueError("Lag 51 rankings or peak slots changed")
        times = {
            str(t.date()): begin(t) + timedelta(minutes=360 + 30 * slot) for t, slot, _ in by_date
        }
        ranks = [ranking[d][0] for d in DATES]
        errors = [int((times[d] - maxima[d]).total_seconds()) for d in DATES]
        rows.append(
            [
                lag,
                *ranks,
                *errors,
                sum(r <= 3 for r in ranks[:3]),
                int(max(ranks) <= 5),
                sum(abs(e) <= 1800 for e in errors),
            ]
        )
    save("lags", header, rows, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
