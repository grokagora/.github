"""Recompute the 72 h scans from the pinned miniSEED files.

This shares prepare.aligned, including the clock correction and gap mask.
The clip offsets, half-hour features, ranking and timing checks are separate
implementations. This is a replay on the same recordings, not a fresh sample.
"""

import csv
import hashlib
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median, quantiles

import numpy as np
from obspy import UTCDateTime, read

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from prepare import aligned

SITES = ("14", "15", "16")
METHODS = ("search", "adjacent", "uniform")
ALMANAC = "fb893c077798230ce5fd8e74edad2bce557a34ba8a702cf4f79d12b31db8b1e7"
MANIFEST = "9c4472699c5af6a8aa2be8688220613dc07c33bb8fb35ce3e6ad4a4bea042895"


def verify_file(path, expected):
    with path.open("rb") as fp:
        if hashlib.file_digest(fp, "sha256").hexdigest() != expected:
            raise ValueError(f"{path.name} changed")


def upper(values):
    if len(values) < 2:
        return values[0] if values else None
    return quantiles(values, n=5, method="inclusive")[-1]


def bins(grid):
    if grid is None:
        return [(0, None, None, None)] * 24
    valid = np.isfinite(grid[:, 0])
    result = []
    for j in range(0, 4320, 180):
        learned, adjacent, uniform = [], [], []
        for i in range(j+3, j+180, 6):
            if not valid[i]:
                continue
            row = grid[i]
            sample = float(row[0])
            learned.append(abs(sample - float(row[51])))
            adjacent.append(abs(sample - float(row[1])))
            if valid[i-3]:
                uniform.append(abs(sample - float(grid[i-3, 0])))
        result.append((int(valid[j:j+180].sum()), upper(learned), upper(adjacent),
                       median(uniform) if uniform else None))
    return result


def contrast(series, method):
    shoulder = series[8:16] if method == "uniform" else series[7:10]+series[14:17]
    a = [v for v in shoulder if v is not None]
    b = [v for v in series[:6]+series[18:] if v is not None]
    if not a or not b:
        return 0.0
    x, y = median(a), median(b)
    return (x-y)/(x+y+1e-8)


def scan(sites, method):
    # This function gets only relative bin counts and amplitudes.
    column = 0 if method == "coverage" else METHODS.index(method)+1
    result = []
    for index in range(121):
        stations, scores = [], []
        for bins_at_site in sites:
            span = bins_at_site[index:index+24]
            counts = [b[0] for b in span]
            if min(sum(counts[6:18]), sum(counts[:6]+counts[18:])) < 1080:
                stations.append("")
                continue
            value = contrast([b[column] for b in span], method)
            stations.append(f"{value:.8f}")
            scores.append(value)
        total = -2.0
        if len(scores) >= 2:
            total = sum(scores)/len(scores) if method == "adjacent" else median(scores)
        result.append((index, len(scores), *stations, f"{total:.8f}"))
    return result


def clock_shift(stream):
    maximum = 0.0
    for trace in stream.select(channel="ATT"):
        good = trace.data != -1
        if good.any():
            shift = trace.data[good] - trace.stats.starttime.timestamp - trace.times()[good]
            maximum = max(maximum, float(np.max(abs(shift))))
    return maximum


def clip(task):
    time, digest = task
    day = time.date().isoformat()
    seed = int(hashlib.sha256(day.encode("ascii")).hexdigest(), 16)
    start = time - timedelta(hours=12, minutes=seed % 2881)
    source = HERE / ".raw" / f"wide-{time:%Y-%j}.mseed"
    verify_file(source, digest)
    stream = read(str(source), format="MSEED")
    shift = clock_shift(stream)
    if shift >= 120:
        raise ValueError(f"Clock offset exceeds padding for {day}")
    sites, trimmed = [[] for _ in SITES], [[] for _ in SITES]
    for i in range(6):
        epoch = UTCDateTime(start + timedelta(hours=12*i))
        pieces = stream.slice(epoch - 120, epoch + 43320)
        for k, station in enumerate(SITES):
            samples = aligned(pieces, station, epoch)
            sites[k].extend(bins(samples))
            # Exploratory seam check. Mask two minutes on each side of the
            # five internal joins and apply the original eligibility rule.
            if samples is not None:
                if i > 0:
                    samples[:12] = np.nan
                if i < 5:
                    samples[-12:] = np.nan
            trimmed[k].extend(bins(samples))
    methods = {method: scan(sites, method) for method in METHODS}
    methods["coverage"] = scan(sites, "coverage")
    methods["trimmed"] = scan(trimmed, "search")
    return day, start, shift, methods


def compare(name, expected):
    with (HERE / name).open() as fp:
        rows = csv.reader(fp)
        next(rows)
        for row, wanted in zip(rows, expected, strict=True):
            if row != list(map(str, wanted)):
                raise ValueError(f"{name} expected {wanted}, got {row}")


def main():
    verify_file(HERE / "moons.csv", ALMANAC)
    verify_file(HERE / "wide.sha256", MANIFEST)
    with (HERE / "moons.csv").open() as fp:
        almanac = {r["full_moon_ut"][:10]: r for r in csv.DictReader(fp)
                   if r["full_moon_ut"] >= "1974"}
    files = {name: digest for digest, name in
             (line.split() for line in (HERE / "wide.sha256").read_text().splitlines())}
    times = [datetime.fromisoformat(r["full_moon_ut"]) for r in almanac.values()]
    tasks = [(t, files[f"wide-{t:%Y-%j}.mseed"]) for t in times]
    if len(tasks) != 47 or len(files) != 47:
        raise ValueError("Unexpected 72 h sample")
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(clip, tasks))

    trials, ranking = [], []
    for day, _, _, methods in results:
        for name in METHODS:
            trials.extend((day, name, *row) for row in methods[name])
    compare("sweep.csv", trials)
    for name in (*METHODS, "trimmed", "coverage"):
        peaks = []
        for day, start, _, methods in results:
            slot, n, *_, score = max(methods[name], key=lambda row: float(row[-1]))
            if n < 2:
                raise ValueError(f"No valid peak for {day} with {name}")
            center = start + timedelta(minutes=360+30*slot)
            target = almanac[day]["maximum"]
            error = midpoint = ""
            if target:
                when = datetime.fromisoformat(target)
                error = int((center-when).total_seconds())
                midpoint = int((start+timedelta(hours=36)-when).total_seconds())
            peaks.append((name, day, almanac[day]["kind"], start.isoformat(),
                          slot, score, center.isoformat(), error, midpoint))
        peaks.sort(key=lambda r: (-float(r[5]), r[1]))
        targets = {r[1]: (i, r[7]) for i, r in enumerate(peaks, 1)
                   if r[2] == "T" or r[1] == "1974-06-04"}
        print(name, "rank and signed error in seconds", targets)
        if name in METHODS:
            ranking.extend((*r, i) for i, r in enumerate(peaks, 1))
    compare("wide.csv", ranking)
    print(f"Matched {len(trials)} scan rows and {len(ranking)} peaks.")
    print("Maximum absolute ATT correction in seconds", max(r[2] for r in results))


if __name__ == "__main__":
    main()
