# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Estimate PSE time offsets and measure S17 leave-one-out recovery."""

import argparse
import csv
from datetime import datetime
from functools import lru_cache

import numpy as np
from obspy import UTCDateTime, read

from acquire_data import CACHE, GRAVITY, HERE, TAPES, TRAINING, sources
import gravity
from align import RATE, STATIONS, classify, records, save, signal_a7, window
from classify import N, WIDTH, correlate, normalized, seconds
from vertical import vertical

CHANNELS = {s: ("mh1", "mh2", "mhz") if s != "14" else ("mh1", "mh2")
            for s in ("12", "14", "15", "16")}


def tape_path(tape):
    name = f"wtn.{tape}"
    if tape in {spec[0] for spec in sources.TAPES.values()}:
        return GRAVITY / ".raw" / name
    return CACHE / name


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


@lru_cache(maxsize=2)
def daily(group, day):
    start = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    filename = CACHE / f"{group}-{day}.mseed"
    if not filename.stat().st_size:
        return ()
    return read(str(filename), format="MSEED", starttime=start+10, endtime=start+86390)


def trace(day, station, channel):
    group = "screen" if station in STATIONS else "followup"
    if day == "1976-101" and station == "14":
        return None
    if not (CACHE / f"{group}-{day}.mseed").exists():
        return vertical(day, station, channel)
    stream = daily(group, day)
    selected = [tr for tr in stream if tr.stats.station == "S" + station and tr.stats.channel == channel.upper()]
    return selected[0] if len(selected) == 1 else None


def align(key, reference):
    t = seconds(key)*RATE
    padding = 180*RATE
    block = window(records(key[:8]), t, 120, padding)
    if block is None:
        raise ValueError(f"No training record: {key}")
    curves = [correlate(a, b) for a, b in zip(normalized(reference), block, strict=True)]
    mean = np.mean(curves, axis=0)
    k = int(np.argmax(abs(mean)))
    return t + k - padding, int(np.sign(mean[k])), float(abs(mean[k]))


def offsets():
    signal_a7.trace = trace
    signal_a7.CHANNELS = {s: ("mh1", "mh2") for s in STATIONS}
    for family, keys in TRAINING.items():
        first = keys[0]
        anchor = seconds(first)*RATE
        reference = window(records(first[:8]), anchor, 120)
        if reference is None:
            raise ValueError(f"No reference: {first}")
        for key in keys:
            t, sign, score = (anchor, 1, 1.0) if key == first else align(key, reference)
            yield family, key, f"{t/RATE:.3f}", sign, f"{score:.8f}", TAPES[key][0]
    for r in rows(GRAVITY / "predictions.csv"):
        if r["eligible"] == "1":
            key = r["event"]
            yield "A22", key, r["aligned_s"], r["sign"], r["early"], sources.TAPES[key][0]


def calibrate(entries):
    gravity.path = tape_path
    for family in (*TRAINING, "A22"):
        group = {r["event"]: r for r in entries if r["family"] == family}
        tapes = {k: gravity.decode(r["tape"], int(k[5:8])) for k, r in group.items()}
        templates = gravity.templates(group, tapes)
        for k, r in group.items():
            yield family, *gravity.test("known", k, r["tape"], float(r["aligned_s"]), int(r["sign"]),
                                        tapes[k], templates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--align-only", action="store_true")
    args = parser.parse_args()
    save("five/offsets.csv", ("family", "event", "aligned_s", "sign", "early", "tape"),
         offsets(), args.check)
    if not args.align_only:
        save("five/calibration.csv", ("family", *gravity.HEADER),
             calibrate(rows(HERE / "offsets.csv")), args.check)


if __name__ == "__main__":
    main()
