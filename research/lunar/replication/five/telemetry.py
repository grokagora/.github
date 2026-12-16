# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Audit count duplicates and compare work-tape times to restored PSE sample tags."""

import argparse
from datetime import datetime

import numpy as np
from obspy import UTCDateTime

from acquire_data import HERE
from train import gravity, rows, save, tape_path, trace

PACKAGES = ("12", "15", "16", "14", "17")
BLOCK = 32


def survivors():
    return [r for r in rows(HERE / "lsg.csv") if r["kind"] != "control" and r["meets_rank"] == "1"]


def channel_words(station):
    if station == "17":
        return range(4, 65, 2)
    return [i+j for i in range(0, 64, 16) for j in (9, 11, 13)]


def training(station, package):
    seen = set()
    for r in rows(HERE / "offsets.csv"):
        tape = r["tape"]
        if tape in seen or (tape == "2.31" and station == "14"):
            continue
        seen.add(tape)
        _, raw = gravity.frames(tape, int(r["event"][5:8]), package)
        yield gravity.measurements(raw, channel_words(station)).astype(">u2").tobytes()


def clock(day, station):
    stamp = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    att = trace(day, station, "att")
    valid = att.data != -1
    control = att.times(reftime=stamp)[valid]
    true = att.data[valid] - stamp.timestamp
    channel = trace(day, station, "mh1")
    nominal = channel.times(reftime=stamp)
    corrected = nominal + np.interp(nominal, control, true-control)
    return channel.data.astype(">u2").tobytes(), corrected


def match(block, adc, first):
    # The first word of each long-period triplet is MH1. Use 128 exact samples.
    segment = block[:, ::3].tobytes()
    i = adc.find(segment)
    if i < 0 or i % 2 or adc.find(segment, i+1) >= 0:
        return None
    return first[i//2]


def examine(station, package, r, train):
    day, anchor = r["id"], float(r["aligned_s"])
    t, frames = gravity.frames(r["tape"], int(day[5:8]), package)
    a, b = np.searchsorted(t, (anchor, anchor+(600 if station == "17" else 1140)))
    if b-a < BLOCK:
        raise ValueError(f"No work-tape segment at {day} S{station}")
    counts = gravity.measurements(frames, channel_words(station)).astype(">u2")
    rest = (counts[:a].tobytes(), counts[b:].tobytes())
    segment = counts[a:b]
    synthetic = int(np.sum(frames[a:b, 0] >> 31))
    rails = int(np.count_nonzero((segment == 0) | (segment == 1023)))
    blocks = list(range(a, b-BLOCK+1, BLOCK))
    same = copied = 0
    drift = []
    if station != "17":
        adc, fixed = clock(day, station)
    for i in blocks:
        block = counts[i:i+BLOCK]
        token = block.tobytes()
        same += any(token in buf for buf in rest)
        copied += any(token in buf for buf in train)
        if station != "17":
            check = match(block, adc, fixed)
            if check is not None:
                drift.append(check-t[i])
    offsets = (["", "", ""] if not drift else
               [f"{v:.6f}" for v in (min(drift), np.median(drift), max(drift))])
    return (day, r["aligned_s"], station, r["tape"], b-a, f"{np.max(np.diff(t[a:b])):.3f}",
            synthetic, rails, len(blocks), same, copied, len(drift) if station != "17" else "", *offsets)


def observations():
    gravity.path = tape_path
    targets = survivors()
    for package, station in enumerate(PACKAGES, 1):
        train = list(training(station, package))
        for r in targets:
            yield examine(station, package, r, train)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    header = ("day", "anchor_s", "station", "tape", "frames", "max_step_s", "synthetic_times", "rails",
              "blocks", "copies_same", "copies_training", "mh1_exact", "min_dt", "median_dt", "max_dt")
    save("five/telemetry.csv", header, observations(), args.check)
