# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Repeat the original confirmation while excluding flagged instrument components."""

import argparse
import csv
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from coda import template
from run import save
from signal_a7 import CHANNELS, RATE, aligned, correlate, station_curve, templates

import numpy as np

PREVIOUS = runpy.run_path(str(HERE.parent / "earlier/run.py"))
DAY = "1975-221"


def curve(station, ref, exclude):
    # A zero template contributes zero to the channel mean. Daily median/MAD
    # scaling cancels the constant divisor, and the original gap mask stays fixed.
    masked = ref.copy()
    if exclude is not None:
        masked[CHANNELS[station].index(exclude)] = 0
    return station_curve(DAY, station, masked)


def results():
    with (HERE.parent / "earlier/results.csv").open(newline="") as stream:
        row, = [r for r in csv.DictReader(stream) if r["day"] == DAY and r["anchor_s"] == "53355.500"]
    core, _ = templates()
    coda = {s: template(s) for s in CHANNELS}
    early, late = {}, {}
    for station in CHANNELS:
        masks = {"12": (None, "mhz"), "14": (None, "mh2", "mh1")}.get(station, (None,))
        for exclude in masks:
            if station in ("12", "14"):
                early[station, exclude] = curve(station, core[station], exclude)
            late[station, exclude] = curve(station, coda[station], exclude)
    for x in (None, "mhz"):
        for y in (None, "mh2", "mh1"):
            mask = {"12": x, "14": y}
            tails = {s: late[s, mask.get(s)] for s in CHANNELS}
            output = PREVIOUS["assess"](row, early["12", x], early["14", y], tails)
            if x is None and y is None:
                if [row[k] for k in PREVIOUS["OUTPUT"]] != list(map(str, output)):
                    raise ValueError("Original confirmation changed")
            yield x or "", y or "", *output


def reference_axes():
    with (HERE.parent / "controls.csv").open(newline="") as stream:
        dates = list(csv.DictReader(stream))
    with (HERE.parent / "earlier/results.csv").open(newline="") as stream:
        dates.extend(r for r in csv.DictReader(stream)
                     if r["label"] == "A7" or (r["day"] == DAY and r["anchor_s"] == "53355.500"))
    ref = templates()[0]["14"]
    tail = template("14")
    for row in dates:
        day = row["day"]
        key = row.get("event") or row["kind"]
        values = [""]*4
        data = aligned(day, "14") if row["anchor_s"] else None
        if data is not None:
            components, gaps = data
            t = round(float(row["anchor_s"])*RATE)
            for i, (start, target) in enumerate(((120, ref), (660, tail))):
                width = target.shape[1]
                pos = t + start*RATE
                if pos + width > len(gaps) or gaps[pos:pos+width].any():
                    continue
                for j, channel in enumerate(target):
                    sample = components[j, pos:pos+width]
                    rho = int(row["sign"])*correlate(channel, sample)[0]
                    if np.isfinite(rho):
                        values[2*i+j] = f"{rho:.7f}"
        yield day, key, row["anchor_s"], *values


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("flanks/components.csv", ("omit12", "omit14", *PREVIOUS["OUTPUT"]), list(results()), args.check)
    save("flanks/axes.csv", ("day", "event", "anchor_s", "early_mh1", "early_mh2", "late_mh1", "late_mh2"),
         list(reference_axes()), args.check)
