# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Compare the timing candidate to Apollo 12 reference waveforms."""

import argparse
import csv
import hashlib
import io
import subprocess
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read, read_inventory
from scipy.signal import correlate

ROOT = Path(__file__).parent
PDS = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/"
STATION = "stationxml.xa.0.sxml"
TARGET = "1977-147-1843"
REFERENCES = ("1975-276-0623", "1977-067-0200", "1977-149-1136")
RATE = 8
LAG = 90 * RATE


def sources(cache):
    cache.mkdir(exist_ok=True, parents=True)
    by_day = defaultdict(dict)
    for line in (ROOT / "sha256.txt").read_text().splitlines():
        digest, name = line.split()
        if name == STATION:
            url = PDS + "metadata/" + name
        else:
            _, _, _, channel, year, day, _, _ = name.split(".")
            url = PDS + f"continuous_waveform/s12/{year}/{day}/{name}"
            by_day[f"{year}-{day}"][channel] = cache / name
        path = cache / name
        raw = path.read_bytes() if path.exists() else subprocess.check_output(
            ["curl", "-fsSL", "--retry", "2", "--max-time", "90", url]
        )
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(f"Checksum failed for {name}")
        if not path.exists():
            path.write_bytes(raw)
    return by_day, read_inventory(str(cache / STATION))


def selection():
    with (ROOT.parent / "events.csv").open() as source:
        rows = list(csv.DictReader(source))
    choices = {"target": [TARGET]}
    for r in rows:
        event = r["event"]
        if not event.startswith("1977-") or r["grade"] != "C":
            continue
        if "12LPX 12LPY 12LPZ" not in r["visible"] or r["updated"] not in {"A", "C"}:
            continue
        kind = "impact" if r["updated"] == "C" else "A1" if r["cluster"] == "1" else "other"
        choices.setdefault(kind, []).append(event)
    for kind, events in choices.items():
        events.sort(key=lambda t: (abs(int(t[5:8]) - 147), t))
        for event in events[:9]:
            yield event, kind


def extract(event, files, inventory):
    stamp = UTCDateTime(datetime.strptime(event, "%Y-%j-%H%M"))
    traces = {}
    gap = 0
    for channel, path in files.items():
        (trace,) = read(str(path), format="MSEED", starttime=stamp - 150, endtime=stamp + 750)
        samples = trace.data.astype(float)
        missing = samples == -1
        edges = np.diff(np.r_[False, missing, False].astype(int))
        runs = np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)
        gap = max(gap, runs.max(initial=0) * trace.stats.delta)
        valid = np.flatnonzero(~missing)
        samples[missing] = np.interp(np.flatnonzero(missing), valid, samples[valid])
        trace.data = samples
        traces[channel] = trace
    mode = traces["mh1"].stats.location
    if gap > 2:
        return mode, gap, None

    # Channel timestamps already include their offsets relative to the ATT clock.
    att = traces["att"]
    clock = att.times(reftime=stamp)
    drift = att.data - stamp.timestamp - clock
    grid = np.arange(-90 * RATE, 570 * RATE) / RATE
    components = []
    for channel in ("mh1", "mh2", "mhz"):
        trace = traces[channel]
        if trace.stats.location != mode:
            raise ValueError(f"Instrument mode mismatch at {event}")
        times = trace.times(reftime=stamp)
        corrected = times + np.interp(times, clock, drift)
        if np.any(np.diff(corrected) <= 0) or grid[0] < corrected[0] or grid[-1] > corrected[-1]:
            raise ValueError(f"Invalid event timing at {event}")
        trace.remove_response(inventory=inventory, output="VEL", pre_filt=(0.3, 0.5, 1.5, 2.0),
                              water_level=None)
        x = np.interp(grid, corrected, trace.data)
        x -= np.median(x)
        limit = 5 * 1.4826 * np.median(np.abs(x))
        components.append(np.clip(x, -limit, limit))
    return mode, gap, np.array(components)


def correlations(template, record):
    # Exclude the reference's horizontal zero-count excursion and its recovery.
    windows = [(0, 120), (300, 480)]
    n = sum((end - start) * RATE for start, end in windows)
    cross = total = squares = center = power = 0
    for start, end in windows:
        lo, hi = start * RATE, end * RATE
        a = template[lo + LAG:hi + LAG]
        b = record[lo:hi + 2 * LAG]
        box = np.ones(len(a))
        cross += correlate(b, a, mode="valid", method="fft")
        total += correlate(b, box, mode="valid", method="fft")
        squares += correlate(b * b, box, mode="valid", method="fft")
        center += a.sum()
        power += a @ a
    return (cross - center * total / n) / np.sqrt((power - center**2 / n) * (squares - total**2 / n))


def compare(template, record):
    curves = np.array([correlations(a, b) for a, b in zip(template, record, strict=True)])
    mean = curves.mean(axis=0)
    peak = np.argmax(abs(mean))
    return ((peak - LAG) / RATE, *curves[:, peak], abs(mean[peak]))


def evaluate(cache):
    files, inventory = sources(cache)
    rows = [("reference", "event", "group", "mode", "max_gap_s", "lag_s",
             "mh1", "mh2", "mhz", "score")]
    references = {}
    for key in REFERENCES:
        _, _, trace = extract(key, files[key[:8]], inventory)
        if trace is None:
            raise ValueError(f"Reference gap at {key}")
        references[key] = trace

    for event, kind in selection():
        mode, gap, record = extract(event, files[event[:8]], inventory)
        for key, template in references.items():
            output = [""] * 5 if record is None else [f"{v:.6f}" for v in compare(template, record)]
            rows.append((key, event, kind, mode, f"{gap:.3f}", *output))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the saved scores")
    parser.add_argument("--cache", type=Path, default=ROOT / ".raw")
    args = parser.parse_args()
    rows = evaluate(args.cache)
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows)
    path = ROOT / "scores.csv"
    if args.check:
        if buf.getvalue() != path.read_text():
            raise SystemExit("Scores differ from the checked run")
    else:
        path.write_text(buf.getvalue())
    for key in REFERENCES:
        scored = [r for r in rows if r[0] == key and r[-1]]
        target = next(float(r[-1]) for r in scored if r[2] == "target")
        positives = [float(r[-1]) for r in scored if r[2] == "A1"]
        negatives = [float(r[-1]) for r in scored if r[2] in {"impact", "other"}]
        auc = np.mean([(p > n) + 0.5 * (p == n) for p in positives for n in negatives])
        ahead = sum(n >= target for n in negatives)
        print(key, f"AUC {auc:.4f}, target {target:.4f}, {ahead}/{len(negatives)} negatives at or above")


if __name__ == "__main__":
    main()
