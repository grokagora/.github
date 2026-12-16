# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Search the frozen dates using S15 and S16 horizontal waveforms only."""

import argparse
import time
from collections import Counter
from datetime import datetime

import numpy as np

from acquire_data import CACHE, HERE
from fetch_pse import dates
from stacks import FAMILIES, HORIZONTAL, stacks
from train import N, RATE, STATIONS, records, save
from flanks.run import station_curve
from run import events, nearby

WINDOWS = (120, 660)
FIELDS = ("day", "anchor_s", "family", "sign", "early_15", "early_16", "late_15", "late_16", "score")
LABEL = ("pool", "event", "actual")
CAP = {"primary": 6, "secondary": 2, "control": 2}


def score(pair, family, templates):
    z = [station_curve(rec, templates[family, station, start], start)
         for start in WINDOWS for station, rec in zip(STATIONS, pair, strict=True)]
    total = sum(z)/2
    sign = np.where(total >= 0, 1, -1)
    a, b, c, d = (x*sign for x in z)
    valid = np.isfinite(total)
    allowed = ((abs(total) >= 7) & (a+b >= 2) & (c+d >= 2) & (a+c >= 2) & (b+d >= 2))
    hits = [(abs(float(total[t])), int(t), family, int(sign[t]), *(x[t] for x in z))
            for t in np.flatnonzero(allowed)]
    return valid, hits


def line(day, hit):
    total, t, family, sign, *z = hit
    return (day, f"{t/RATE:.3f}", family, sign, *(f"{v:.6f}" for v in z), f"{total:.6f}")


def rank(hit):
    return -hit[0], hit[1], hit[2]


def scan(day, templates, catalog):
    local = list(nearby(day, catalog))
    pair = records(day)
    valid = np.ones(N, bool)
    peaks = []
    for family in FAMILIES:
        mask, hits = score(pair, family, templates)
        valid &= mask
        peaks.extend(hits)
    peaks.sort(key=rank)
    unlisted = valid.copy()
    controls = []
    for t, key, label in local:
        unlisted[max(0, t-1800*RATE):t+1800*RATE+1] = False
        if key[:8] != day:
            continue
        match = next((p for p in peaks if abs(t-p[1]) <= 180*RATE), None)
        controls.append((key, label, *(line(day, match) if match else (day, *([""]*8)))))
    chosen, times = [], []
    for peak in peaks:
        t = peak[1]
        if any(abs(t-s) < 1800*RATE for s in times):
            continue
        near = [(abs(t-s), key, label) for s, key, label in local if abs(t-s) <= 1800*RATE]
        if not near:
            label = ("primary", "", "")
        else:
            distance, event, actual = min(near)
            if distance > 180*RATE:
                continue
            if any(k in FAMILIES for _, _, k in near):
                if actual != peak[2]:
                    continue
                label = ("control", event, actual)
            else:
                label = ("secondary", event, actual)
        times.append(t)
        chosen.append((peak[0], label, line(day, peak)))
    coverage = (day, f"{valid.sum()/RATE:.3f}", f"{unlisted.sum()/RATE:.3f}", len(peaks))
    return coverage, controls, chosen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stream", action="store_true", help="wait for concurrent archive retrieval")
    args = parser.parse_args()
    templates, counts = stacks(STATIONS, HORIZONTAL, WINDOWS)
    catalog = list(events())
    coverage, controls, all_peaks = [], [], []
    for day in dates("screen"):
        if args.stream:
            deadline = time.monotonic() + 180
            while not (CACHE / f"screen-{day}.mseed").exists() and time.monotonic() < deadline:
                time.sleep(1)
        record, matched, peaks = scan(day, templates, catalog)
        coverage.append(record)
        controls.extend(matched)
        all_peaks.extend(peaks)
        print(day, len(peaks), flush=True)
    eligible = Counter()
    assigned = []
    used = []
    for _, label, result in sorted(all_peaks, key=lambda x: (-x[0], x[2][0], float(x[2][1]))):
        day, anchor, family = result[:3]
        key = label[0], family
        t = datetime.strptime(day, "%Y-%j").toordinal()*86400+float(anchor)
        if eligible[key] >= CAP[label[0]] or any(abs(t-s) < 1800 for s in used):
            continue
        eligible[key] += 1
        used.append(t)
        assigned.append((*label, *result))
    save("five/stack_counts.csv", ("family", "station", "start_s", "count"), counts, args.check)
    save("five/coverage.csv", ("day", "valid_s", "unlisted_s", "threshold_samples"), coverage, args.check)
    save("five/catalog.csv", ("event", "actual", *FIELDS), controls, args.check)
    save("five/peaks.csv", (*LABEL, *FIELDS), [(*l, *v) for _, l, v in all_peaks], args.check)
    save("five/selected.csv", (*LABEL, *FIELDS), assigned, args.check)


if __name__ == "__main__":
    main()
