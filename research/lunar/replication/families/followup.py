# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Apply the frozen S15/S16 alignments at S12/S14 without adjusting the lag."""

import argparse
import csv
from collections import Counter

import numpy as np
from scipy.ndimage import maximum_filter1d, minimum_filter1d

from classify import HERE, N, RATE, WIDTH, aligned, correlate, normalized, save, seconds, signal_a7, trace, window
from design import REFERENCES

STATIONS = ("12", "14")


def rows(path):
    with (HERE / path).open() as source:
        return list(csv.DictReader(source))


def candidates():
    tests = rows("classifications.csv")
    controls = [r for r in tests if r["kind"] == "positive"]
    negatives = [r for r in tests if r["kind"] == "negative"]
    correct = Counter(r["actual"] for r in controls if r["actual"] == r["prediction"])
    wrong = {r["prediction"] for r in controls if r["actual"] != r["prediction"]}
    spurious = Counter(r["prediction"] for r in negatives)
    eligible = {f for f in REFERENCES if correct[f] >= 2 and f not in wrong
                and len(negatives) >= 20 and spurious[f] <= 1}
    comparisons = rows("comparisons.csv")
    for item in tests:
        label = item["prediction"]
        if item["kind"] != "unlisted" or label not in eligible:
            continue
        key = item["day"], item["anchor_s"]
        group = [r for r in comparisons if (r["day"], r["anchor_s"]) == key
                 and r["label"] == label and r["score"]]
        group.sort(key=lambda r: (float(r["score"]), r["reference"]), reverse=True)
        yield *key, label, group[:2]


def template(station, match):
    ref = match["reference"]
    t = round((seconds(ref) + float(match["lag_s"])) * RATE)
    data = window([aligned(ref[:8], station)], t, 120)
    if data is None:
        return None
    return int(match["sign"]) * normalized(data)


def station_curve(station, day, matches):
    output = np.full(N, np.nan)
    record = aligned(day, station)
    refs = [template(station, m) for m in matches]
    if record is None or any(ref is None for ref in refs):
        return output
    data, bad = record
    gaps = np.cumsum(np.r_[0, bad], dtype=int)
    indices = np.arange(len(gaps) - WIDTH)
    anchors = indices - 120 * RATE
    valid = (gaps[WIDTH:] == gaps[:-WIDTH]) & (anchors >= 0)
    for channel in data:
        hi = maximum_filter1d(channel, WIDTH)
        lo = minimum_filter1d(channel, WIDTH)
        valid &= (hi - lo)[indices + WIDTH//2] >= 1e-10
    scores = [correlate(a, b) for ref in refs for a, b in zip(ref, data, strict=True)]
    output[anchors[valid]] = np.mean(scores, axis=0)[valid]
    return output


def evaluate(day, anchor, label, matches):
    i = round(float(anchor) * RATE)
    curves = np.array([station_curve(s, day, matches) for s in STATIONS])
    scores = curves[:, i]
    total = curves.sum(axis=0)
    indices = np.arange(i % RATE, N, RATE)
    usable = (abs(indices - i) > 1200 * RATE) & np.isfinite(total[indices])
    nulls = total[indices[usable]]
    means = [f"{x:.8f}" if np.isfinite(x) else "" for x in scores]
    result = (day, anchor, label, *means, len(nulls))
    if not np.isfinite(total[i]):
        return *result, "", "", 0
    high = int(np.sum(nulls >= total[i]))
    fraction = (high + 1) / (len(nulls) + 1)
    passed = len(nulls) >= 10000 and fraction <= 0.05 / 45 and min(scores) > 0
    return *result, high, f"{fraction:.8f}", int(passed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    signal_a7.trace = trace
    signal_a7.CHANNELS = {s: ("mh1", "mh2") for s in STATIONS}
    output = [evaluate(*query) for query in candidates()]
    header = ("day", "anchor_s", "family", "s12", "s14", "shifts", "at_least_as_high", "tail", "pass")
    save("families/followup.csv", header, output, args.check)
