"""Measure optical eclipse centers without opening a coordinate table."""

import argparse
import csv
import gzip
from collections import defaultdict
from datetime import datetime, timedelta
from statistics import median

from shield import HERE, TARGETS, darkness, outside, present, save


def measurements():
    with (HERE.parent / "moons.csv").open() as fp:
        times = {r["full_moon_ut"][:10]: datetime.fromisoformat(r["full_moon_ut"]) for r in csv.DictReader(fp)}
    bins = defaultdict(lambda: defaultdict(list))
    for name in ("shield", "optical"):
        with gzip.open(HERE / f"{name}-raw.csv.gz", "rt") as fp:
            for r in csv.DictReader(fp):
                d, site = r["date"], r["site"]
                if name == "shield" and d not in TARGETS:
                    continue
                if r["channel"] not in ("AX4", "AX5", "AX6"):
                    continue
                if site == "12" and r["channel"] != "AX5":
                    continue
                i = 360 + int((datetime.fromisoformat(r["utc"]) - times[d]).total_seconds() // 60)
                if not 0 <= i < 720:
                    raise ValueError(f"Outside clip at {r['utc']}")
                bins[d, site][i].append(int(r["count"]))
    for (d, site), slots in sorted(bins.items()):
        yield d, site, times[d] - timedelta(hours=6), [median(slots[i]) if i in slots else None for i in range(720)]


def timings():
    yield ["date", "site", "channel", "baseline", "valid", "start", "end", "minutes", "accepted", "mid_utc"]
    for d, site, origin, series in measurements():
        valid = len(present(series[180:540]))
        baseline = outside(series) if present(series[:180] + series[-180:]) else 0
        run = darkness(series) if baseline > 10 else None
        row = [d, site, "AX5" if site == "12" else "pooled", baseline, valid]
        if not run:
            yield row + ["", "", 0, 0, ""]
            continue
        a, b = run
        edges = [origin + timedelta(minutes=i) for i in run]
        bright = [any(x > baseline / 10 for x in present(region))
                  for region in [series[a-3:a], series[b:b+3]]]
        ok = valid >= 270 and b - a >= 30 and all(bright)
        mid = origin + timedelta(minutes=(a+b)/2)
        yield row + [t.isoformat() + "Z" for t in edges] + [b-a, int(ok), mid.isoformat()+"Z" if ok else ""]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("optical-times", timings(), args.check)
