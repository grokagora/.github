# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Apply the three-station follow-up to 25 new dates in 1975."""

import argparse
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from coda import BEGIN, template
from fetch import CACHE
from run import N, PICKS, confirm, events, examine, save
from signal_a7 import CHANNELS, RATE, START, station_curve, templates

DATES = tuple(f"1975-{k+d:03d}" for k in (139, 166, 194, 221, 248) for d in range(-2, 3))
OUTPUT = (
    "s12_early_z", "s14_early_z", "s12_coda_z", "s15_coda_z", "s16_coda_z", "s14_coda_z",
    "shifts", "at_least_as_high", "tail", "three_stations", "s12_max", "s14_max",
    "four_shifts", "four_at_least_as_high", "four_tail", "four_stations",
)


def freeze():
    names = sorted(p for p in CACHE.glob("*.mseed") if "-".join(p.name.split(".")[4:6]) in DATES)
    (HERE / "sha256.txt").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in names
    ))


def screen(stack, check):
    coverage, picks, labels = [], [], []
    catalog = list(events())
    for day in DATES:
        row, selected, matches = examine(day, stack, catalog)
        coverage.append(row)
        picks.extend(selected)
        labels.extend(matches)
    save("earlier/coverage.csv", ("day", "joint_s", "s15_n", "s16_n"), coverage, check)
    save("earlier/picks.csv", PICKS, picks, check)
    save("earlier/catalog.csv", ("event", "label", *PICKS), labels, check)


def assess(row, a, b, late):
    sign = int(row["sign"])
    i = round(float(row["anchor_s"]) * RATE)
    j = i + (BEGIN - START) * RATE
    early = [sign * x[i] for x in (a, b)]
    scores = [sign * x[j] if j < N else np.nan for x in late.values()]
    values = [f"{v:.5f}" if np.isfinite(v) else "" for v in [*early, *scores]]
    ix = np.arange(i % RATE, N - (j - i), RATE)
    ix = ix[abs(ix - i) >= 1200 * RATE]
    sums = sign * (a[ix] + late["12"][ix + (j - i)])
    sums = sums[np.isfinite(sums)]
    high, p, passed = "", "", False
    if np.isfinite(early[0] + scores[0]):
        high = int(np.sum(sums >= early[0] + scores[0]))
        p = (1 + high) / (1 + len(sums))
        passed = (min(float(row["s15_z"]), float(row["s16_z"])) >= 3
                  and float(row["screen"]) >= 8 and early[0] >= 4
                  and all(z >= 3 for z in scores[:3])
                  and len(sums) >= 10000 and p <= .05 / 75)
        p = f"{p:.8f}"
    x, y, n, k, tail, four = confirm([row[h] for h in PICKS], a, b)
    four = int(four and (k + 1) / (n + 1) <= .05 / 75)
    return (*values, len(sums), high, p, int(passed), x, y, n, k, tail, four)


def followup(stack, check):
    by_day = defaultdict(list)
    for name in ("picks.csv", "catalog.csv"):
        with (HERE / name).open() as source:
            for row in csv.DictReader(source):
                if row["pass_screen"] == "1":
                    by_day[row["day"]].append(row)
    coda = {s: template(s) for s in CHANNELS}
    output = []
    for day, peaks in sorted(by_day.items()):
        a, b = [station_curve(day, s, stack[s]) for s in ("12", "14")]
        late = {s: station_curve(day, s, ref) for s, ref in coda.items()}
        for row in peaks:
            key = row.get("event", ""), row.get("label", "")
            output.append((*key, *(row[h] for h in PICKS), *assess(row, a, b, late)))
    save("earlier/results.csv", ("event", "label", *PICKS, *OUTPUT), output, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", choices=("screen", "confirm", "all"), default="all")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    if args.freeze:
        freeze()
        return
    stack, _ = templates()
    if args.stage in ("screen", "all"):
        screen(stack, args.check)
    if args.stage in ("confirm", "all"):
        followup(stack, args.check)


if __name__ == "__main__":
    main()
