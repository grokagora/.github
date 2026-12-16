# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the held-out passive channels at the frozen alignment times."""

import argparse
from collections import defaultdict

import numpy as np
from scipy.ndimage import maximum_filter1d, minimum_filter1d

from acquire_data import HERE
from stacks import HORIZONTAL, VERTICAL, stacks
from train import N, RATE, WIDTH, correlate, records, rows, save

TESTS = {
    "horizontal": (("12", "14"), HORIZONTAL, (120, 660)),
    "vertical": (("12", "15", "16"), VERTICAL, (120,)),
}
ID = ("pool", "day", "anchor_s", "family", "sign")
TAIL = ("shifts", "at_least_as_high", "tail", "passes")


def valid(record):
    if record is None:
        return np.zeros(N-WIDTH+1, bool)
    data, bad = record
    gaps = np.cumsum(np.r_[0, bad], dtype=int)
    keep = gaps[WIDTH:] == gaps[:-WIDTH]
    for x in data:
        span = maximum_filter1d(x, WIDTH) - minimum_filter1d(x, WIDTH)
        keep &= span[WIDTH//2:1-WIDTH//2] >= 1e-10
    return keep


def station_curve(record, keep, station, family, starts, stacks):
    if record is None:
        return np.full(N, np.nan)
    data, _ = record
    total = np.zeros(N)
    for start in starts:
        ref = stacks[family, station, start]
        curves = [correlate(a, b) for a, b in zip(ref, data, strict=True)]
        values = np.mean(curves, axis=0)
        values[~keep] = np.nan
        first = start*RATE
        total[:len(values)-first] += values[first:]
        total[len(values)-first:] = np.nan
    return total / len(starts)


def evaluate(row, curves):
    index = round(float(row["anchor_s"])*RATE)
    scores = int(row["sign"])*curves
    joint = scores.mean(axis=0)
    shifts = np.arange(index%RATE, N, RATE)
    shifts = shifts[(abs(shifts-index) > 1200*RATE) & np.isfinite(joint[shifts])]
    values = scores[:, index]
    formatted = [f"{v:.8f}" if np.isfinite(v) else "" for v in values]
    result = (*(row[k] for k in ID), *formatted, len(shifts))
    if not np.isfinite(joint[index]):
        return *result, "", "", 0
    high = int(np.sum(joint[shifts] >= joint[index]))
    p = (1+high)/(1+len(shifts))
    passed = min(values) > 0 and len(shifts) >= 10000 and p <= .01
    return *result, high, f"{p:.8f}", int(passed)


def test(stations, channels, intervals, groups):
    templates, _ = stacks(stations, channels, intervals)
    for day, by_family in groups.items():
        data = records(day, stations)
        usable = [valid(rec) for rec in data]
        for family, entries in by_family.items():
            curves = np.stack([station_curve(x, keep, s, family, intervals, templates)
                               for x, keep, s in zip(data, usable, stations, strict=True)])
            for entry in entries:
                yield evaluate(entry, curves)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows(HERE / "selected.csv"):
        groups[row["day"]][row["family"]].append(row)
    for kind, spec in TESTS.items():
        header = (*ID, *("s"+s for s in spec[0]), *TAIL)
        save(f"five/{kind}.csv", header, test(*spec, groups), args.check)


if __name__ == "__main__":
    main()
