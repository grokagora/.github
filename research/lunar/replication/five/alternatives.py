# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check short-period overlaps, remove their instruments and compare A17 records."""

import argparse
from datetime import datetime

import numpy as np

from followup import ID, TAIL, evaluate, station_curve, valid
from acquire_data import HERE
from diagnostics import keep_times, equipment, off_rails
from rivals import compare, segments
from stacks import HORIZONTAL, VERTICAL, configure, stacks
from telemetry import survivors
from train import RATE, WIDTH, classify, normalized, records, rows, save, seconds, signal_a7, trace, window

A17 = ("1977-200-0838", "1977-227-0427", "1977-254-0601")


def tests():
    return [r for r in survivors() if r["family"] == "A74"]


def masked():
    hardware = equipment(tests())
    overlaps = rows(HERE / "overlaps.csv")
    for channels, intervals in ((HORIZONTAL, (120, 660)), (VERTICAL, (120,))):
        templates, _ = stacks(("14", "15") if channels == HORIZONTAL else ("15",), channels, intervals)
        for r in tests():
            day = r["id"]
            site = "14" if day == "1976-071" else "15"
            if site == "14" and channels == VERTICAL:
                continue
            start = datetime.strptime(day, "%Y-%j")
            keep = keep_times(day, site, hardware)
            for overlap in overlaps:
                if overlap["day"] != day or not overlap["table"].startswith("S"+site) or overlap["overlap"] != "1":
                    continue
                a, b = [(datetime.fromisoformat(overlap[k])-start).total_seconds() for k in ("start", "end")]
                keep[max(0, int((a-20)*RATE)):int((b+20)*RATE)+1] = False
            t = round(float(r["aligned_s"])*RATE)
            data = records(day, (site,))
            for j, channel in enumerate(channels):
                off, _ = off_rails(day, site, channel)
                for offset in intervals:
                    index = t+offset*RATE
                    clean = (off & keep)[index:index+WIDTH]
                    q = window(data, t, offset)[j]
                    ref = templates["A74", site, offset][j]
                    score = ""
                    if clean.sum() >= 60*RATE:
                        score = f"{normalized(q[clean]) @ normalized(ref[clean]):.8f}"
                    yield (day, r["aligned_s"], site, channel, offset, f"{clean.sum()/RATE:.3f}", score)


def exclude(day, sites, channels, intervals):
    templates, _ = stacks(sites, channels, intervals)
    entry, = [r for r in rows(HERE / "selected.csv") if r["day"] == day and r["family"] == "A74"]
    curves = np.stack([station_curve(x, valid(x), s, "A74", intervals, templates)
                       for x, s in zip(records(day, sites), sites, strict=True)])
    return evaluate(entry, curves)


def expanded_trace(day, station, channel):
    if day == "1977-227":
        stream = classify.daily("screen", day)
        group = stream.select(station="S"+station, channel=channel.upper())
        return group[0] if len(group) == 1 else None
    return trace(day, station, channel)


def new_refs():
    configure(("15", "16"), HORIZONTAL)
    signal_a7.trace = expanded_trace
    examples = {key: segments(key[:8], seconds(key)*RATE, 180*RATE) for key in A17}
    queries = [(r["id"], r["aligned_s"]) for r in survivors()]
    queries.extend((k[:8], f"{seconds(k):.3f}") for k in A17)
    for day, anchor in queries:
        query = segments(day, round(float(anchor)*RATE), 0)
        for ref, data in examples.items():
            if day == ref[:8]:
                continue
            result = ("",)*5 if data is None or query is None else compare(normalized(query), data)
            yield (day, anchor, ref, *result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/without_sp.csv", ("day", "anchor_s", "station", "channel", "start_s", "kept_s", "correlation"),
         masked(), args.check)
    horizontal = exclude("1976-071", ("12",), HORIZONTAL, (120, 660))
    vertical = exclude("1977-148", ("12", "16"), VERTICAL, (120,))
    save("five/stations.csv", (*ID, "s12", "s16", *TAIL),
         [(*horizontal[:6], "", *horizontal[6:]), vertical], args.check)
    save("five/a17.csv", ("day", "anchor_s", "reference", "lag_s", "sign", "early", "late", "mean"),
         new_refs(), args.check)
