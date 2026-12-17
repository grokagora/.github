"""Measure the pooling change separately from the original eclipse search."""

import argparse
import csv
import gzip
from datetime import timedelta

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from continuous_bins import HEADER, METHODS, RULES
from continuous_fetch import BEGIN, END, HERE
from earlier import START
from learn import contrasts
from rank import save

THRESHOLD = 0.18
STEP = timedelta(minutes=30)
DATES = ("1974-11-29", "1975-05-25", "1975-11-18", "1974-06-04")


def read(name, start, end):
    with gzip.open(HERE / f"{name}.csv.gz", "rt") as fp:
        rows = csv.reader(fp)
        if tuple(next(rows)) != HEADER:
            raise ValueError(f"Unexpected columns in {name}")
        values = [[float(x) if x else np.nan for x in r[2:]] for r in rows]
    return np.array(values).reshape((end - start).days * 48, 3, -1)


def coverage(counts):
    windows = sliding_window_view(counts, 24, axis=0)
    inside = windows[:, :, 6:18].sum(axis=2)
    return (inside >= 1080) & (windows.sum(axis=2) - inside >= 1080)


def scores(data, method):
    windows = sliding_window_view(data[:, :, METHODS.index(method) + 1], 24, axis=0)
    spec = RULES[method]
    return contrasts(windows, spec["inner"], spec["outer"])


def daily(start, good, values, minimum=3, pool="min"):
    active = good.sum(axis=1) >= minimum
    if pool == "min":
        combined = np.where(good, values, np.inf).min(axis=1)
    else:
        combined = np.median(values, axis=1)
    bins = np.pad(
        np.where(active, combined, -2.0), (12, 11), constant_values=-2
    ).reshape(-1, 48)
    rows = []
    for i, block in enumerate(bins):
        day = start + timedelta(days=i)
        slots = np.flatnonzero(block > -2)
        if not len(slots):
            rows.append([day.date(), 0, "", "", "", "", "", ""])
            continue
        peak, offset = max((round(float(block[j]), 8), -int(j)) for j in slots)
        index = 48 * i - offset - 12
        t = day - offset * STEP
        sites = [f"{v:.8f}" if ok else "" for v, ok in zip(values[index], good[index])]
        rows.append(
            [
                day.date(),
                len(slots),
                t.isoformat(timespec="minutes"),
                f"{peak:.8f}",
                "",
                *sites,
            ]
        )
    order = sorted((r for r in rows if r[1]), key=lambda r: (-float(r[3]), r[0]))
    for rank, row in enumerate(order, 1):
        row[4] = rank
    return rows


def trials(data, good):
    for method in METHODS:
        values = scores(data, method)
        for pool in ("min", "median"):
            table = daily(BEGIN, good, values, pool=pool)
            ranks = {str(r[0]): r[4] for r in table}
            yield method, pool, *(ranks[d] for d in DATES)


def required(centers):
    starts = np.flatnonzero(centers)
    changes = np.zeros(centers.size + 24, dtype=np.int32)
    changes[starts] = 1
    changes[starts + 24] -= 1
    return changes[:-1].cumsum() > 0


def work(start, good, values):
    active = good.all(axis=1)
    full = active & (values.min(axis=1) >= THRESHOLD)
    costs = []
    for site in range(3):
        costs.append(int(required(active).sum()))
        active &= values[:, site] >= THRESHOLD
    np.testing.assert_array_equal(active, full)
    for i in np.flatnonzero(full):
        print(
            (start + STEP * int(i + 12)).isoformat(timespec="minutes"),
            f"{min(values[i]):.8f}",
        )
    baseline = costs[0] * 3
    return (
        start.date(),
        int(good.all(axis=1).sum()),
        int(full.sum()),
        baseline,
        *costs,
        sum(costs),
    )


def main(check, later_only):
    late = read("halfhours", BEGIN, END)
    good = coverage(late[:, :, 0])
    save("pooling", ["method", "pool", *DATES], trials(late, good), check)
    columns = ("day", "centers", "peak", "score", "rank", "S14", "S15", "S16")
    values = scores(late, "band")
    save("two_sites", columns, daily(BEGIN, good, values, 2), check)
    save("agreement", columns, daily(BEGIN, good, values), check)
    cost = work(BEGIN, good, values)
    print(cost)
    if later_only:
        return
    early = read("earlier", START, BEGIN)
    good = coverage(early[:, :, 0])
    values = scores(early, "band")
    save("background_early", columns, daily(START, good, values), check)
    early_cost = work(START, good, values)
    print(early_cost)
    save(
        "band_cost",
        ("start", "centers", "hits", "full", "S14", "S15", "S16", "staged"),
        [cost, early_cost],
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--later-only", action="store_true")
    args = parser.parse_args()
    main(args.check, args.later_only)
