"""Find early repeaters with the four fixed late-mission templates."""

import argparse
import csv
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read

from acquire_gap import HERE, RAW, batches, key

sys.path.insert(0, str(HERE.parent))
from screen import FAMILIES, FIELDS, HORIZONTAL, RATE, STATIONS, WINDOWS, events, line, nearby, rank, records, score, stacks
from train import signal_a7

PEAK = ("pool", "event", "actual", "offset_s", *FIELDS)
COVERAGE = ("day", "valid_s", "off_catalog_s", "above", "retained")
CONTROLS = ("event", "actual", "matched", "offset_s", "score")
LIMIT = 10


def lookup(stream, day):
    start = UTCDateTime(day.isoformat())
    slices = list(stream.slice(start + 10, start + 86390))

    def trace(_, station, channel):
        parts = [tr for tr in slices if tr.stats.station == "S" + station and tr.stats.channel == channel.upper()]
        return parts[0] if len(parts) == 1 else None
    return trace


def init():
    global templates, catalog
    templates, _ = stacks(STATIONS, HORIZONTAL, WINDOWS)
    catalog = list(events())


def search(day, stream):
    name = key(day)
    signal_a7.trace = lookup(stream, day)
    pair = records(name)
    valid = np.ones(86400*RATE, bool)
    hits = []
    for family in FAMILIES:
        mask, candidates = score(pair, family, templates)
        valid &= mask
        hits.extend(candidates)
    hits.sort(key=rank)
    local = list(nearby(name, catalog))
    away = valid.copy()
    for t, _, _ in local:
        away[max(0,t-1800*RATE):t+1800*RATE+1] = False
    kept, times = [], []
    for hit in hits:
        _, t, family, *_ = hit
        if any(abs(t-s) < 1800*RATE for s in times):
            continue
        times.append(t)
        near = [(abs(t-s), event, label, (t-s)/RATE)
                for s, event, label in local if abs(t-s) <= 1800*RATE]
        group, event, label, offset = "outside", "", "", ""
        if near:
            distance, event, label, offset = min(near)
            if distance <= 180*RATE and label == family:
                group = "known"
            elif distance <= 180*RATE and all(label != family for _, _, label, _ in near):
                group = "other"
            else:
                group = "nearby"
        kept.append((group, event, label, offset, *line(name, hit)))
    controls = []
    for t, event, label in local:
        if label not in FAMILIES or not event.startswith(name):
            continue
        ok = [h for h in hits if h[2] == label and abs(h[1]-t) <= 180*RATE]
        if ok:
            h = ok[0]
            controls.append((event, label, 1, (h[1]-t)/RATE, f"{h[0]:.6f}"))
            if not any(k[0] == "known" and k[1] == event for k in kept):
                kept.append(("control", event, label, (h[1]-t)/RATE, *line(name,h)))
        else:
            controls.append((event,label,0,"",""))
    coverage = (name, float(valid.sum()/RATE), float(away.sum()/RATE), len(hits), len(times))
    return coverage, kept, controls


def run_batch(interval):
    start, end = interval
    name = key(start)
    source = RAW / f"scan-{name}.mseed"
    deadline = time.monotonic() + 300
    while not source.exists() and time.monotonic() < deadline:
        time.sleep(1)
    stream = read(str(source), format="MSEED")
    results = [search(start + timedelta(days=i), stream) for i in range((end-start).days+1)]
    (RAW / f"{name}.json").write_text(json.dumps(results))
    return name, sum(r[0][1] for r in results), sum(r[0][-1] for r in results)


def save(name, header, data, check):
    path = HERE / (name+".csv")
    if check:
        with path.open() as stream:
            if list(csv.reader(stream)) != [list(header), *[list(map(str,row)) for row in data]]:
                raise ValueError(f"{name} changed")
        return
    with path.open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(data)


def collect(check):
    coverage, peaks, controls = [], [], []
    for start, _ in batches():
        for counts, found, entries in json.loads((RAW / f"{key(start)}.json").read_text()):
            coverage.append(counts)
            peaks.extend(found)
            controls.extend(entries)
    peaks.sort(key=lambda r: (-float(r[-1]), r[4], float(r[5]), r[6]))
    selected, slots = [], Counter()
    for row in peaks:
        pool, family = row[0], row[6]
        if pool in ("known", "control") or (pool in ("other", "outside") and slots[pool,family]<LIMIT):
            selected.append(row)
            slots[pool,family] += 1
    save("coverage", COVERAGE, coverage, check)
    save("peaks", PEAK, peaks, check)
    save("controls", CONTROLS, controls, check)
    save("selected", PEAK, selected, check)
    print(slots)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    remaining = [b for b in batches() if not args.resume or not (RAW / f"{key(b[0])}.json").exists()]
    if remaining:
        with ProcessPoolExecutor(args.workers, initializer=init) as pool:
            for name, usable, count in pool.map(run_batch, remaining):
                print(name, round(usable/3600,1), count, flush=True)
    collect(args.check)
