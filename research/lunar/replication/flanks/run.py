# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the waveform outside both intervals used to select the August A7 candidate."""

import argparse
import csv
import io
import sys
from itertools import groupby
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from signal_a7 import DAY, RATE, TRAINING, aligned, correlate, normalized, seconds

INTERVALS = {"before": (-180, -120, ("15", "16")), "leading": (15, 75, ("15", "16")),
             "trailing": (1200, 1740, ("12", "15", "16"))}


def rows(name):
    with (HERE.parent / name).open(newline="") as stream:
        return list(csv.DictReader(stream))


def templates():
    delays = [(r["event"], float(r["lag_s"]), int(r["sign"])) for r in rows("alignment.csv")]
    training = [(TRAINING[0], 0, 1), *delays]
    if tuple(x[0] for x in training) != TRAINING:
        raise ValueError("Unexpected template set")
    stack = {name: {s: [] for s in group} for name, (_, _, group) in INTERVALS.items()}
    for key, delay, sign in training:
        t = round((seconds(key) + delay) * RATE)
        for station in ("12", "15", "16"):
            data, gaps = aligned(key[:8], station)
            for name, (start, end, stations) in INTERVALS.items():
                if station not in stations:
                    continue
                section = slice(t + start*RATE, t + end*RATE)
                if gaps[section].any():
                    raise ValueError(f"Training gap at {key}, station {station}")
                stack[name][station].append(sign * normalized(data[:, section]))
    return {name: {station: normalized(sum(items)) for station, items in values.items()}
            for name, values in stack.items()}


def station_curve(record, template, start):
    output = np.full(DAY*RATE, np.nan)
    if record is None:
        return output
    data, bad = record
    width = template.shape[1]
    gaps = np.cumsum(np.r_[0, bad], dtype=int)
    anchors = np.arange(len(gaps)-width) - start * RATE
    valid = (gaps[width:] == gaps[:-width]) & (anchors >= 0) & (anchors < len(output))
    if valid.sum() < 600*RATE:
        return output
    scores = np.mean([correlate(a, b) for a, b in zip(template, data, strict=True)], axis=0)[valid]
    center = np.median(scores)
    scale = 1.4826 * np.median(np.abs(scores-center))
    if scale > 0:
        output[anchors[valid]] = (scores-center)/scale
    return output


def compare(curves, anchor, sign):
    index = round(anchor*RATE)
    scores = np.array([s[index] for s in curves.values()]) * sign
    total = sum(curves.values()) * sign / np.sqrt(len(curves))
    ix = np.arange(index % RATE, len(total), RATE)
    shifts = total[ix[np.abs(ix-index) >= 2400*RATE]]
    shifts = shifts[np.isfinite(shifts)]
    value = total[index]
    detail = dict(zip(curves, scores, strict=True))
    fields = [f"{detail[s]:.7f}" if np.isfinite(detail.get(s, np.nan)) else "" for s in ("12","15","16")]
    if not np.isfinite(value):
        return [*fields, "", len(shifts), "", "", ""]
    above = np.count_nonzero(shifts >= value)
    fraction = (1 + above) / (1 + len(shifts))
    flag = int(fraction <= 0.01 and (scores > 0).sum() >= 2) if len(shifts) >= 10000 else ""
    return [*fields, f"{value:.7f}", len(shifts), above, f"{fraction:.9f}", flag]


def run(cases):
    refs = templates()
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow("day kind anchor_s sign interval s12 s15 s16 score shifts at_least tail signal".split())
    for day, entries in groupby(sorted(cases, key=lambda x:x["day"]), key=lambda x:x["day"]):
        entries = list(entries)
        curves = {k:{} for k in INTERVALS}
        for s in ("12","15","16"):
            record = aligned(day, s)
            for k, (start, _, group) in INTERVALS.items():
                if s in group:
                    curves[k][s] = station_curve(record, refs[k][s], start)
        for r in entries:
            for k, traces in curves.items():
                row = [day, r["kind"], r["anchor_s"], r["sign"], k]
                result = compare(traces, float(r["anchor_s"]), int(r["sign"])) if r["anchor_s"] else [""]*8
                table.writerow([*row, *result])
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--neighbors", action="store_true")
    args = parser.parse_args()
    if args.neighbors:
        sys.path.insert(0, str(HERE.parent / "transfer/neighbors"))
        from survey import configure, transfer
        import signal_a7

        configure()
        signal_a7.trace = transfer.trace
        cases = rows("transfer/neighbors/picks.csv")
        path = HERE / "neighbors.csv"
    else:
        cases = rows("controls.csv") + rows("earlier/picks.csv")
        path = HERE / "scores.csv"
    result = run(cases)
    if args.check:
        if result != path.read_text():
            raise SystemExit("Correlations changed")
    else:
        path.write_text(result)
