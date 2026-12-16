# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the waveform outside both intervals used to select A74 candidates."""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter1d, minimum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stacks import configure, HORIZONTAL
from train import HERE, N, RATE, correlate, normalized, records, rows, save

PAIRS = (("15", "16"), ("12", "14"))
STATIONS = PAIRS[0] + PAIRS[1]
FIELDS = ("kind", "day", "anchor_s", "interval", "first", "second", "n1", "n2", "r1", "r2",
          "shifts", "as_high", "tail", "passes", "peak1_s", "peak2_s", "joint_peak_s")


def intervals(station):
    for name, (start, end) in (("early", (32 if station == "15" else 64, 78)),
                               ("late", (1200, 1800))):
        if name == "early" and station not in PAIRS[0]:
            continue
        yield name, start*RATE, end*RATE
        yield "pre-" + name, -end*RATE, -start*RATE


def train():
    examples = defaultdict(list)
    for row in rows(HERE / "offsets.csv"):
        if row["family"] != "A74":
            continue
        t = round(float(row["aligned_s"])*RATE)
        for station, record in zip(STATIONS, records(row["event"][:8], STATIONS), strict=True):
            if record is None:
                continue
            data, gaps = record
            for name, lo, hi in intervals(station):
                if t + lo < 0 or t + hi > N or gaps[t+lo:t+hi].any():
                    continue
                x = data[:, t+lo:t+hi]
                if np.all(np.ptp(x, axis=1) >= 1e-10):
                    examples[station, name].append(int(row["sign"])*normalized(x))
    return {key: (len(blocks), normalized(np.sum(blocks, axis=0)))
            for key, blocks in examples.items() if len(blocks) >= 2}


def curve(record, ref, offset):
    values = np.full(N, np.nan)
    if record is None or ref is None:
        return values
    data, bad = record
    width = ref.shape[1]
    count = np.cumsum(np.r_[0, bad], dtype=int)
    keep = count[width:] == count[:-width]
    scores = []
    for template, x in zip(ref, data, strict=True):
        span = maximum_filter1d(x, width) - minimum_filter1d(x, width)
        keep &= span[width//2:1-width//2] >= 1e-10
        scores.append(correlate(template, x))
    starts = np.flatnonzero(keep)
    starts = starts[(starts >= offset) & (starts < N + offset)]
    values[starts - offset] = np.mean(scores, axis=0)[starts]
    return values


def peak(scores, t):
    ix = np.arange(t-RATE, t+RATE+1)
    ix = ix[np.isfinite(scores[ix])]
    if not len(ix):
        return ""
    return f"{(ix[np.argmax(scores[ix])]-t)/RATE:.3f}"


def evaluate(curves, t):
    a, b = curves
    combined = (a+b)/2
    shifts = np.arange(t % RATE, N, RATE)
    shifts = shifts[(abs(shifts-t) > 2400*RATE) & np.isfinite(combined[shifts])]
    scores = [f"{x[t]:.8f}" if np.isfinite(x[t]) else "" for x in curves]
    peaks = [peak(x, t) for x in (a, b, combined)]
    if not np.isfinite(combined[t]):
        return *scores, len(shifts), "", "", 0, *peaks
    high = int(np.sum(combined[shifts] >= combined[t]))
    rank = (high+1)/(len(shifts)+1)
    passed = len(shifts) >= 10000 and rank <= .0125 and min(a[t], b[t]) > 0
    return *scores, len(shifts), high, f"{rank:.8f}", int(passed), *peaks


def targets():
    for row in rows(HERE / "forecasts.csv"):
        yield "known", row["event"][:8], row["aligned_s"], int(row["sign"])
    for row in rows(HERE / "selected.csv"):
        if row["day"] in {"1976-071", "1977-148"} and row["family"] == "A74":
            yield "candidate", row["day"], row["anchor_s"], int(row["sign"])


def test():
    configure(STATIONS, HORIZONTAL)
    templates = train()
    for kind, day, anchor, sign in targets():
        t = round(float(anchor)*RATE)
        for pair in PAIRS if kind == "candidate" else PAIRS[:1]:
            curves = defaultdict(list)
            counts = defaultdict(list)
            for station, record in zip(pair, records(day, pair), strict=True):
                for name, offset, _ in intervals(station):
                    count, ref = templates.get((station, name), (0, None))
                    counts[name].append(count)
                    curves[name].append(sign*curve(record, ref, offset))
            for name, pair_curves in curves.items():
                yield kind, day, anchor, name, *pair, *counts[name], *evaluate(pair_curves, t)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/physical/edges.csv", FIELDS, test(), args.check)
