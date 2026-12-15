# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Screen A7 candidates in two stations and test them in two others."""

import argparse
import csv
import io
from datetime import datetime

import numpy as np
from scipy.ndimage import maximum_filter1d

from fetch import ROOT
from plan import CONTROLS, SEARCH
from signal_a7 import DAY, RATE, seconds, station_curve, templates

ALLOW = RATE // 4
N = DAY * RATE
PICKS = ("day", "kind", "anchor_s", "sign", "s15_z", "s16_z", "screen", "pass_screen")
CHECKS = ("s12_z", "s14_z", "shifts", "at_least_as_high", "tail", "pass_replication")


def save(name, header, rows, check):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    path = ROOT / name
    if check:
        if path.read_text() != buf.getvalue():
            raise ValueError(f"{name} differs from the saved analysis")
    else:
        path.write_text(buf.getvalue())


def events():
    with (ROOT.parent / "events.csv").open() as source:
        for row in csv.DictReader(source):
            key = row["event"]
            when = datetime.strptime(key, "%Y-%j-%H%M")
            label = row["updated"] + row["cluster"]
            yield when, key, label or "unknown"


def neighborhood(x, sign):
    shifted = np.where(np.isfinite(x), sign * x, -np.inf)
    return maximum_filter1d(shifted, 2 * ALLOW + 1, mode="constant", cval=-np.inf)


def screen(x, y):
    sign = np.where(x < 0, -1, 1)
    other = np.where(sign > 0, neighborhood(y, 1), neighborhood(y, -1))
    score = (abs(x) + other) / np.sqrt(2)
    valid = np.isfinite(score)
    passed = valid & (abs(x) >= 2.5) & (other >= 2.5) & (score >= 4.5)
    return sign, other, score, valid, passed


def strongest(score, allowed):
    if not allowed.any():
        return None
    return int(np.argmax(np.where(allowed, score, -np.inf)))


def nearby(day, catalog):
    start = datetime.strptime(day, "%Y-%j")
    for when, key, label in catalog:
        offset = int((when - start).total_seconds())
        if -1800 <= offset < DAY + 1800:
            yield offset * RATE, key, label


def examine(day, stack, catalog, target=None):
    x = station_curve(day, "15", stack["15"])
    y = station_curve(day, "16", stack["16"])
    signs, other, score, valid, passed = screen(x, y)
    samples = np.arange(N)
    coverage = (day, f"{valid.sum()/RATE:.3f}", np.isfinite(x).sum(), np.isfinite(y).sum())
    picks = []
    matches = []

    def result(i, kind):
        if i is None:
            return (day, kind, "", "", "", "", "", 0)
        return (day, kind, f"{i / RATE:.3f}", signs[i], f"{abs(x[i]):.5f}",
                f"{other[i]:.5f}", f"{score[i]:.5f}", int(passed[i]))

    if target:
        center = seconds(target) * RATE
        peak = strongest(score, valid & (abs(samples - center) <= 120 * RATE))
        picks.append(result(peak, target))
    allowed = passed.copy()
    for t, key, label in nearby(day, catalog):
        allowed[max(0, t - 1800 * RATE):t + 1800 * RATE + 1] = False
        if key[:8] != day or (target and abs(t - center) <= 1800 * RATE):
            continue
        peak = strongest(score, valid & (abs(samples - t) <= 120 * RATE))
        matches.append((key, label, *result(peak, "control" if target else "search")))
    if not target:
        for _ in range(3):
            i = strongest(score, allowed)
            if i is None:
                break
            picks.append(result(i, "unlisted"))
            allowed[abs(samples - i) < 1800 * RATE] = False
    return coverage, picks, matches


def confirm(pick, a, b):
    if not int(pick[-1]):
        return ("", "", "", "", "", 0)
    i = round(float(pick[2]) * RATE)
    sign = int(pick[3])
    x, y = neighborhood(a, sign), neighborhood(b, sign)
    shifts = np.arange(i % RATE, N, RATE)
    usable = (abs(shifts - i) >= 600 * RATE) & np.isfinite(x[shifts] + y[shifts])
    totals = (x[shifts] + y[shifts])[usable]
    shown = tuple(f"{v:.5f}" if np.isfinite(v) else "" for v in (x[i], y[i]))
    if not np.isfinite(x[i] + y[i]):
        return (*shown, len(totals), "", "", 0)
    high = int(np.sum(totals >= x[i] + y[i]))
    p = (1 + high) / (1 + len(totals))
    passed = min(x[i], y[i]) >= 2.5 and len(totals) >= 10000 and p <= .05 / 60
    return (*shown, len(totals), high, f"{p:.8f}", int(passed))


def replicate(picks, stack):
    output = []
    last = None
    for pick in picks:
        day = pick[0]
        if day != last:
            a = station_curve(day, "12", stack["12"])
            b = station_curve(day, "14", stack["14"])
            last = day
        output.append((*pick, *confirm(pick, a, b)))
    return output


def analyze(stack, check, controls):
    catalog = list(events())
    coverage, picks, matches = [], [], []
    for key in CONTROLS if controls else SEARCH:
        row, selected, labels = examine(key[:8], stack, catalog, key if controls else None)
        coverage.append(row)
        picks.extend(selected)
        matches.extend(labels)
        print(row[:2], len(selected), flush=True)
    label = "controls" if controls else "search"
    save(f"{label}_coverage.csv", ("day", "joint_s", "s15_n", "s16_n"), coverage, check)
    save(f"{label}_catalog.csv", ("event", "label", *PICKS), matches, check)
    if controls:
        results = replicate(picks, stack)
        save("controls.csv", (*PICKS, *CHECKS), results, check)
    else:
        save("picks.csv", PICKS, picks, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("controls", "screen", "confirm", "all"), default="all")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stack, offsets = templates()
    save("alignment.csv", ("event", "lag_s", "sign", *(f"s{s}" for s in stack)), offsets, args.check)
    if args.stage in ("controls", "all"):
        analyze(stack, args.check, True)
    if args.stage in ("screen", "all"):
        analyze(stack, args.check, False)
    if args.stage in ("confirm", "all"):
        with (ROOT / "picks.csv").open() as source:
            picks = list(csv.reader(source))[1:]
        results = replicate(picks, stack)
        save("replication.csv", (*PICKS, *CHECKS), results, args.check)


if __name__ == "__main__":
    main()
