"""Summarize XA records once on a common UTC grid, preserving the coverage mask."""

import argparse
import csv
import gzip
import io
import json
import random
import time
from datetime import timedelta

import numpy as np
from obspy import UTCDateTime, read

from continuous_fetch import HERE, MANIFEST, digest, intervals
from learn import STATIONS, STATS, extract, summaries
from prepare import aligned

METHODS = ("search", "second", "adjacent", "uniform", "energy", "band")
HEADER = ("utc", "station", "blocks", *METHODS)
RULES = json.loads((HERE / "rules.json").read_text())
RULES["second"] = dict(RULES["search"], input=53)


def features(blocks, method):
    rule = RULES[method]
    values = extract(blocks, rule["input"])
    return summaries(values)[STATS.index(rule["stat"]), 0]


def reduce_file(start, end, path):
    clock = time.perf_counter_ns
    then = clock()
    stream = read(str(path), format="MSEED") if path.stat().st_size else None
    costs = {"read": clock() - then, "align": 0, **dict.fromkeys(METHODS, 0)}
    rng = random.Random(start.isoformat())
    rows = []
    t = start
    while t < end:
        then = clock()
        epoch = UTCDateTime(t)
        piece = stream.slice(epoch - 120, epoch + 43320) if stream else []
        costs["align"] += clock() - then
        for station in STATIONS:
            then = clock()
            blocks = aligned(piece, station, epoch) if piece else None
            costs["align"] += clock() - then
            counts = np.zeros(24, int)
            values = np.full((len(METHODS), 24), np.nan)
            if blocks is not None:
                counts = np.isfinite(blocks[:, 0]).reshape(24, 180).sum(axis=1)
                for i in rng.sample(range(len(METHODS)), len(METHODS)):
                    method = METHODS[i]
                    then = clock()
                    values[i] = features(blocks, method)
                    costs[method] += clock() - then
            for i, n in enumerate(counts):
                minute = t + timedelta(minutes=30 * i)
                fields = [repr(float(v)) if np.isfinite(v) else "" for v in values[:, i]]
                rows.append([minute.isoformat(timespec="minutes"), station, n, *fields])
        t += timedelta(hours=12)
    return sorted(rows), costs


def cache(start, end, path):
    output = path.with_suffix(".csv")
    meta = path.with_suffix(".json")
    if meta.exists() and output.exists():
        info = json.loads(meta.read_text())
        if digest(path) != info["source"] or digest(output) != info["bins"]:
            raise ValueError(f"Stale cache for {start.date()}")
        return
    rows, costs = reduce_file(start, end, path)
    with output.open("w") as fp:
        csv.writer(fp, lineterminator="\n").writerows(rows)
    info = {"source": digest(path), "bins": digest(output), "time_ns": costs}
    meta.write_text(json.dumps(info) + "\n")
    print(output.name, len(rows), flush=True)


def combine(check):
    hashes = []
    times = []
    data = io.BytesIO()
    data.write((",".join(HEADER) + "\n").encode())
    for _, _, path in intervals():
        info = json.loads(path.with_suffix(".json").read_text())
        hashes.append(f"{info['source']}  {path.name}\n")
        times.append([path.name, *info["time_ns"].values()])
        data.write(path.with_suffix(".csv").read_bytes())
    if MANIFEST.read_text() != "".join(hashes):
        raise ValueError("Check continuous.sha256")
    target = HERE / "halfhours.csv.gz"
    if check:
        if gzip.decompress(target.read_bytes()) != data.getvalue():
            raise ValueError("Half-hour summaries changed")
        return
    target.write_bytes(gzip.compress(data.getvalue(), compresslevel=6, mtime=0))
    with (HERE / "continuous_time.csv").open("w") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(["source", "read", "align", *METHODS])
        writer.writerows(times)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--follow", action="store_true", help="Wait for the downloader")
    args = parser.parse_args()
    for start, end, path in intervals():
        while args.follow and not path.exists():
            time.sleep(2)
        cache(start, end, path)
    while args.follow and not MANIFEST.exists():
        time.sleep(1)
    combine(args.check)
