# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Apply the station pause measure to all three speakers on the same journal page."""

import argparse
import hashlib
import re
import subprocess

import numpy as np
from motion import HERE, stamp, table
from pause import LOCAL, T1, T2, measures, scan

WIDTHS = np.arange(10, 46)
JOURNAL = "https://apollojournals.org/alsj/a15/a15.heatflow2.html"
SHA = "a72bc815426150e52e276c9d21d32deb500df027073c341364606e87e7850482"


def calls():
    path = HERE / ".raw/heatflow2.html"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        subprocess.run(["curl", "-fsSL", "--retry", "3", JOURNAL, "-o", path], check=True)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Transcript changed. Check timestamps against calls.csv.")
    text = re.sub("<[^>]+>", "", data.decode("latin-1"))
    lines = re.findall(r"^\s*147:(\d\d):(\d\d)\s*([A-Za-z]+):", text, re.MULTILINE)
    rows = [(16 * 3600 + 34 * 60 + int(m) * 60 + int(s), who) for m, s, who in lines]
    labels = dict(rows)
    roles = {
        labels[16 * 3600 + 58 * 60 + 42]: "commander",
        labels[16 * 3600 + 58 * 60 + 44]: "Houston",
        labels[T1]: "pilot",
    }
    return np.array([s for s, _ in rows]), np.array([roles[who] for _, who in rows])


def ratios():
    t, changes, values = measures(HERE.parents[1])
    starts = np.arange(*LOCAL)
    grid = []
    for width in WIDTHS:
        m, _ = scan(t, values["SP"], starts, width, 0.8)
        flanks = np.minimum(np.roll(m, width), np.roll(m, -width))
        ok = (starts - width >= LOCAL[0]) & (starts + 2 * width <= LOCAL[1]) & (flanks > 0)
        for change in changes:
            ok &= (change < starts - width) | (change >= starts + 2 * width)
        grid.append(np.divide(m, flanks, out=np.full_like(m, np.nan), where=ok))
    return np.column_stack(grid)


def summaries(grid):
    return {
        "20s": grid[:, 10],
        "36s": grid[:, 26],
        "best": np.min(grid, axis=1),
        "median": np.median(grid, axis=1),
    }


def ranks(values, mask, idx):
    target = values[idx]
    if not np.isfinite(target) or not mask[idx]:
        raise ValueError("Missing target")
    pool = values[mask & np.isfinite(values)]
    return [len(pool), round(target, 6), int((pool < target).sum()) + 1, int((pool <= target).sum())]


def main(check):
    times, who = calls()
    grid = ratios()
    idx = times - LOCAL[0]
    scores = summaries(grid[idx])
    details = []
    for j, k in enumerate(idx):
        best = WIDTHS[grid[k].argmin()] if np.isfinite(scores["best"][j]) else ""
        vals = [round(v[j], 6) if np.isfinite(v[j]) else "" for v in scores.values()]
        details.append([stamp(times[j]), who[j], best, *vals])
    table(details, "calls.csv", "utc role best_s ratio20 ratio36 best median", check)
    far = np.minimum(abs(times - T1), abs(times - T2)) > 60
    report = []
    for target in (T1, T2):
        (i,) = np.flatnonzero((times == target) & (who == "pilot"))
        for group, select in [("pilot", who == "pilot"), ("all", np.ones(len(times), bool))]:
            for buffer in (0, 60):
                take = select.copy()
                if buffer:
                    take &= far
                    take[i] = True
                for name, values in scores.items():
                    report.append([stamp(target), group, buffer, name, *ranks(values, take, i)])
    gap = T2 - T1
    i = T1 - LOCAL[0]
    valid = np.ones(len(grid) - gap, bool)
    for name, values in summaries(grid).items():
        joint = np.maximum(values[:-gap], values[gap:])
        report.append(["both", "station8", 0, name, *ranks(joint, valid, i)])
    table(report, "speech.csv", "target reference buffer_s method eligible ratio rank_lo rank_hi", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    main(parser.parse_args().check)
