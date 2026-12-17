"""Measure Apollo 15 cable warming relative to geometric sunrise, without seismic inputs."""

import argparse
import csv
import hashlib
import itertools
import math
import subprocess
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

PDS = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split"
FILES = {
    "TC12": (
        "a15p1f3_split.tab",
        "f0e8150e8b3450998a6a717244b82e2f60623e6dfa9912ae10703247b2b5ef7c",
    ),
    "TC22": (
        "a15p2f3_split.tab",
        "3793c59ef786e411781d11676426030edf6f824b5c94cc49c88e7824cb8dff01",
    ),
}
HEADER = (
    "sunrise_utc",
    "channel",
    "cap_min",
    "n",
    "flagged",
    "covered_fraction",
    "eligible",
    "candidates",
    "begin_utc",
    "end_utc",
    "peak_utc",
    "peak_h",
    "k_per_h",
    "gain_k",
    "first_utc",
    "first_h",
)


def rows(cache, channel):
    name, digest = FILES[channel]
    path = cache / name
    if not path.exists():
        path.write_bytes(
            subprocess.check_output(["curl", "-fsSL", "--retry", "2", f"{PDS}/{name}"])
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name} checksum mismatch")
    with path.open() as fp:
        for record in csv.DictReader(fp):
            value = float(record[channel])
            if math.isfinite(value) and value > 0:
                yield datetime.fromisoformat(record["Time"]), value, int(record["flags"])


def utc(t):
    return t.isoformat().replace("+00:00", "Z")


def measure(dawn, channel, records, cap):
    start, end = dawn - timedelta(hours=2), dawn + timedelta(hours=28)
    limit = cap * 60
    span = timedelta(seconds=2 * limit)
    subset = [(t, v, f) for t, v, f in records if start - span <= t <= end + span]
    good = [(t, v) for t, v, f in subset if not f]
    n = sum(start <= t <= end for t, _ in good)
    flags = sum(start <= t <= end and f != 0 for t, _, f in subset)
    covered = 0.0
    rises = []
    for i, ((a, u), (b, v)) in enumerate(itertools.pairwise(good)):
        gap = (b - a).total_seconds()
        if not 0 < gap <= limit:
            continue
        covered += max(0.0, (min(b, end) - max(a, start)).total_seconds())
        middle = a + (b - a) / 2
        if not start <= middle <= end or i == 0 or i + 2 >= len(good):
            continue
        left, prev = good[i - 1]
        right, after = good[i + 2]
        if not (
            0 < (a - left).total_seconds() <= limit and 0 < (right - b).total_seconds() <= limit
        ):
            continue
        rate = (v - u) * 3600 / gap
        if rate >= 5 and v - u >= 0.5 and prev <= u + 1 and after >= v - 1:
            rises.append((middle, rate, a, b, v - u))
    fraction = covered / (end - start).total_seconds()
    eligible = fraction >= 0.8
    head = (utc(dawn), channel, cap, n, flags, f"{fraction:.6f}", int(eligible), len(rises))
    if not eligible or not rises:
        return (*head, *("",) * 8)
    peak, speed, a, b, gain = max(rises, key=lambda x: x[1])
    first = rises[0][0]
    return (
        *head,
        utc(a),
        utc(b),
        utc(peak),
        f"{(peak - dawn).total_seconds() / 3600:.6f}",
        f"{speed:.5f}",
        f"{gain:.5f}",
        utc(first),
        f"{(first - dawn).total_seconds() / 3600:.6f}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache", type=Path, default=Path(__file__).parent.parent / ".raw" / "cables"
    )
    parser.add_argument(
        "--horizon", type=Path, default=Path(__file__).parent.parent / "geometry/horizon.csv"
    )
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "cable_dawn.csv")
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    with args.horizon.open() as fp:
        dates = [
            datetime.fromisoformat(r["utc"])
            for r in csv.DictReader(fp)
            if r["station"] == "S15" and r["event"] == "sunrise"
        ]
    if len(dates) != 46:
        raise ValueError("Unexpected S15 horizon table")
    measured = []
    for channel in FILES:
        records = sorted(rows(args.cache, channel))
        for cap in (15, 150):
            data = [measure(t, channel, records, cap) for t in dates]
            measured.extend(data)
            hits = [float(r[11]) for r in data if r[11]]
            print(channel, cap, "min", "eligible", sum(r[6] for r in data), "picks", len(hits))
            if hits:
                print("Lag in hours, min/median/max", min(hits), median(hits), max(hits))
    with args.output.open("w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(sorted(measured))


if __name__ == "__main__":
    main()
