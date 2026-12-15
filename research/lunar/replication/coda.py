# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Test separate coda templates at the original times without shifting or flipping."""

import argparse
import csv
from collections import defaultdict

import numpy as np

from fetch import ROOT, TRAINING
from run import N, save
from signal_a7 import CHANNELS, RATE, START, aligned, normalized, seconds, station_curve

BEGIN = 660
FINISH = 1140
CORE = ("12", "15", "16")


def rows(name):
    with (ROOT / name).open() as source:
        return list(csv.DictReader(source))


def template(station):
    offsets = {TRAINING[0]: (0, 1)}
    for row in rows("alignment.csv"):
        offsets[row["event"]] = (float(row["lag_s"]), int(row["sign"]))
    segments = []
    for key, (lag, sign) in offsets.items():
        anchor = round((seconds(key) + lag) * RATE)
        x, bad = aligned(key[:8], station)
        window = slice(anchor + BEGIN * RATE, anchor + FINISH * RATE)
        if bad[window].any():
            raise ValueError(f"Training coda has a gap at {key} S{station}")
        segments.append(sign * normalized(x[:, window]))
    return normalized(np.sum(segments, axis=0))


def selected():
    by_day = defaultdict(list)
    for name in ("controls.csv", "controls_catalog.csv", "picks.csv", "search_catalog.csv"):
        for row in rows(name):
            if row["pass_screen"] == "1":
                by_day[row["day"]].append(row)
    return by_day


def match(row, curves):
    index = round(float(row["anchor_s"]) * RATE) + (BEGIN - START) * RATE
    sign = int(row["sign"])
    if index >= N:
        return ("", "", "", "", 0, "", "", 0)
    scores = {s: sign * curve[index] for s, curve in curves.items()}
    text = [f"{v:.5f}" if np.isfinite(v) else "" for v in scores.values()]
    ix = np.arange(index % RATE, N, RATE)
    ix = ix[abs(ix - index) >= 1200 * RATE]
    sums = sign * sum(curves[s][ix] for s in CORE)
    sums = sums[np.isfinite(sums)]
    values = [scores[s] for s in CORE]
    if not np.all(np.isfinite(values)):
        return (*text, len(sums), "", "", 0)
    high = int(np.sum(sums >= sum(values)))
    p = (1 + high) / (1 + len(sums))
    passed = min(values) >= 3 and len(sums) >= 10000 and p <= .05 / 155
    return (*text, len(sums), high, f"{p:.8f}", int(passed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stack = {s: template(s) for s in CHANNELS}
    header = ("day", "kind", "event", "anchor_s", "sign", *(f"s{s}_z" for s in stack),
              "shifts", "at_least_as_high", "tail", "pass_coda")
    output = []
    for day, peaks in sorted(selected().items()):
        curves = {s: station_curve(day, s, t) for s, t in stack.items()}
        for row in peaks:
            result = match(row, curves)
            output.append((day, row["kind"], row.get("event", ""), row["anchor_s"],
                           row["sign"], *result))
    save("coda.csv", header, output, args.check)


if __name__ == "__main__":
    main()
