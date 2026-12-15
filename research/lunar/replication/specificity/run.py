# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Rank unstacked catalog records using one lag and polarity over eighteen comparisons."""

import argparse
import csv
import io
import sys
from itertools import groupby
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from signal_a7 import RATE, TRAINING, aligned, correlate, normalized, seconds

DATE = "1975-221"
ANCHORS = (53355.5, 47040, 55740)
WINDOWS = ((120, 600), (660, 1140))
LAG = 120


def rows(name):
    with (HERE.parent / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def library():
    dates = {r["day"] for name in ("controls.csv", "search_coverage.csv", "earlier/coverage.csv")
             for r in rows(name)}
    dates.discard(DATE)
    return sorted((r["event"], "A" + r["cluster"]) for r in rows("../events.csv")
                  if r["event"][:8] in dates and r["event"] not in TRAINING
                  and r["cluster"].isdigit() and int(r["cluster"]) > 0)


def record(day):
    stations = [aligned(day, s) for s in ("12", "15", "16")]
    if any(r is None for r in stations):
        return None
    return np.vstack([r[0] for r in stations]), np.logical_or.reduce([r[1] for r in stations])


def segments(data, anchor, lag):
    if data is None:
        return None
    channels, bad = data
    parts = []
    for a, b in WINDOWS:
        lo, hi = int((anchor+a-lag)*RATE), int((anchor+b+lag)*RATE)
        if lo < 0 or hi > len(bad) or np.any(bad[lo:hi]):
            return None
        parts.append(channels[:, lo:hi])
    return np.array(parts)


def compare(query, reference):
    curves = np.array([[correlate(a, b) for a, b in zip(left, right, strict=True)]
                       for left, right in zip(query, reference, strict=True)])
    mean = curves.mean(axis=(0, 1))
    peak = np.argmax(abs(mean))
    sign = 1 if mean[peak] >= 0 else -1
    window = curves[:, :, peak].mean(axis=1) * sign
    return [peak / RATE - LAG, sign, *[f"{v:.8f}" for v in [*window, abs(mean[peak])]]]


def results():
    target = record(DATE)
    queries = {}
    for anchor in ANCHORS:
        snippet = segments(target, anchor, 0)
        if snippet is not None:
            queries[anchor] = normalized(snippet)
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["event", "source", "anchor", "lag", "sign", "early", "late", "mean"])
    for day, events in groupby(library(), key=lambda item: item[0][:8]):
        data = record(day)
        for key, label in events:
            ref = segments(data, seconds(key), LAG)
            for anchor in ANCHORS:
                result = [""]*5 if ref is None or anchor not in queries else compare(queries[anchor], ref)
                table.writerow([key, label, anchor, *result])
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "scores.csv"
    data = results()
    if args.check:
        if path.read_text() != data:
            raise SystemExit("Source comparison changed")
    else:
        path.write_text(data)
