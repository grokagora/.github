"""Measure the Apollo 17 distance comparison one Earth day before and after the shadow."""

import csv
import gzip
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import ground_archive
import numpy as np
from clock_io import rows, save
from ground_waves import DT, MID, N, correlate, mask, rms
from shadow_array import DISTANCE, ECLIPSES
from shadow_check import events
from shadow_wave import BASE, data_file, lspe, pair, traces

OUT = Path(__file__).resolve().parent
CACHE = OUT / ".raw" / "shadow_days"


def dates():
    for moon in lspe.moons():
        if moon.date().isoformat() in ECLIPSES:
            for n in (-1, 1):
                yield moon, n, moon + timedelta(days=n)


def load():
    index = ground_archive.directory()
    ground_archive.CACHE = CACHE
    inventory = [
        (h, g, lspe.name(h, g)) for _, _, t in dates() for h in lspe.hours(t) for g in lspe.GEOS
    ]
    with ThreadPoolExecutor(max_workers=4) as pool:
        payloads = pool.map(
            ground_archive.waveform, [index[name.rsplit("/", 1)[1]] for _, _, name in inventory]
        )
        files = {name: data for (_, _, name), data in zip(inventory, payloads, strict=True)}
    digests = {(h.isoformat(), str(g)): sha256(files[name]).hexdigest() for h, g, name in inventory}
    save(OUT / "shadow_days_hours.csv", "hour geo sha256", ([*k, v] for k, v in digests.items()))
    return SimpleNamespace(read=files.__getitem__), digests


def levels(x):
    z = np.fft.rfft((x - x.mean(axis=2, keepdims=True)) * np.hanning(N))[:, :, MID]
    u = z / np.maximum(abs(z), 1e-100)
    for k in DISTANCE:
        a, b = [u[int(g) - 1] for g in k]
        c = correlate(a, b)
        yield [rms(c[mask(d)]) for d in (1.4, 2.4)]


def assess(archive, digests, center, bounds):
    times, blocks = [], []
    for h in lspe.hours(center):
        t, x = pair(traces(archive, h, digests, lspe.GEOS), lspe.GEOS)
        times.append(t + (h - center).total_seconds())
        blocks.append(x)
    t = np.concatenate(times)
    data = np.concatenate(blocks, axis=1)
    inner = abs(t) < 7200
    outer = (abs(t) >= 10800) & (abs(t) < 21600)
    valid = min(inner.sum() * N * DT / 14400, outer.sum() * N * DT / 21600) >= 0.75
    keep = np.ones(len(t), dtype=bool)
    gap = N * DT / 2 + 120
    for a, b in bounds:
        start, end = (a - center).total_seconds() - gap, (b - center).total_seconds() + gap
        if start < t[-1] and end > t[0]:
            keep &= (t < start) | (t > end)
    for label, rule in (("all", np.ones(len(t), bool)), ("cut", keep)):
        active = [np.flatnonzero(rule & m) for m in (inner, outer)]
        n = min(map(len, active))
        header = [label, *map(len, active), n]
        if not valid or not n:
            yield [*header, *[""] * 6]
            continue
        windows = []
        for indices in active:
            select = indices[np.floor((np.arange(n) + 0.5) * len(indices) / n).astype(int)]
            windows.append(np.array(list(levels(data[:, select]))))
        change = windows[0] - windows[1]
        scores = []
        for g in lspe.GEOS:
            preferred = np.array([int(str(g) not in k) for k in DISTANCE])
            ordered = change[np.arange(6), preferred]
            opposite = change[np.arange(6), 1 - preferred]
            scores.append(np.mean(ordered - opposite))
            if g == 3:
                all_pairs = ordered.mean()
                positives = (ordered > 0).sum()
        yield [*header, *scores, all_pairs, positives]


def main():
    bounds = events()
    other, hashes = load()
    with gzip.open(BASE / "lspe-wave-hours.csv.gz", "rt") as inp:
        digests = {(r["hour"], r["geo"]): r["sha256"] for r in csv.DictReader(inp)}
    original = {(r["moon"], r["sample"]): r for r in rows(OUT / "shadow_check.csv")}
    results = []
    with data_file() as archive:
        for moon in lspe.moons():
            key = moon.date().isoformat()
            if key not in ECLIPSES:
                continue
            for n in (-1, 0, 1):
                center = moon + timedelta(days=n)
                source = (other, hashes) if n else (archive, digests)
                for case in assess(*source, center, bounds):
                    if not n and not np.isclose(
                        case[6], float(original[key, case[0]]["g3"]), atol=1e-8, rtol=0
                    ):
                        raise ValueError(f"Original geometry changed at {center}")
                    results.append([key, n, center.isoformat(), *case])
    save(
        OUT / "shadow_days.csv",
        "moon days center sample inner outer retained g1 g2 g3 g4 mean_change positive_pairs",
        results,
    )


if __name__ == "__main__":
    main()
