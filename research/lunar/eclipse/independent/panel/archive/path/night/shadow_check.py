"""Balance exposure, cut Grade A detections and try every central geophone."""

import csv
import gzip
from collections import defaultdict
from datetime import datetime
from hashlib import sha256

import numpy as np
from clock_io import rows, save
from ground_waves import DT, MID, N, correlate, mask, rms
from shadow_array import DISTANCE
from shadow_wave import BASE, OUT, data_file, lspe, pair, traces


def events():
    path = BASE / ".raw" / "grade-a.csv"
    if (
        sha256(path.read_bytes()).hexdigest()
        != "c3ee72f706b1f8bbbced6ee81f98ed10f3e23c8bb99616242f89a6ff2d3ba82d"
    ):
        raise ValueError("Grade A file changed")
    bounds = defaultdict(list)
    for r in rows(path):
        bounds[r["evid"]].extend(
            [datetime.fromisoformat(r[k]) for k in ("ft_arrival_time", "envelope_end_time")]
        )
    return [(min(b), max(b)) for b in bounds.values()]


def strengths(x):
    z = np.fft.rfft((x - x.mean(axis=2, keepdims=True)) * np.hanning(N))[:, :, MID]
    u = z / np.maximum(abs(z), 1e-100)
    for key in DISTANCE:
        a, b = [u[int(k) - 1] for k in key]
        c = correlate(a, b)
        yield rms(c[mask(1.4)]) - rms(c[mask(2.4)])


def assess(archive):
    bounds = events()
    with gzip.open(BASE / "lspe-wave-hours.csv.gz", "rt") as inp:
        digests = {(r["hour"], r["geo"]): r["sha256"] for r in csv.DictReader(inp)}
    active = {r["moon"] for r in rows(OUT / "shadow_wave_change.csv")}
    for moon in lspe.moons():
        date = moon.date().isoformat()
        if date not in active:
            continue
        times, pieces = [], []
        for h in lspe.hours(moon):
            t, x = pair(traces(archive, h, digests, lspe.GEOS), lspe.GEOS)
            times.append(t + (h - moon).total_seconds())
            pieces.append(x)
        t = np.concatenate(times)
        x = np.concatenate(pieces, axis=1)
        gap = N * DT / 2 + 120
        use = np.ones(t.size, dtype=bool)
        for a, b in bounds:
            start, end = (a - moon).total_seconds() - gap, (b - moon).total_seconds() + gap
            if start < t[-1] and end > t[0]:
                use &= (t < start) | (t > end)
        for name, keep in (("all", np.ones(t.size, dtype=bool)), ("cut", use)):
            core = np.flatnonzero(keep & (abs(t) < 7200))
            outer = np.flatnonzero(keep & (abs(t) >= 10800) & (abs(t) < 21600))
            n = min(len(core), len(outer))
            data = []
            for indices in (core, outer):
                select = indices[np.floor((np.arange(n) + 0.5) * len(indices) / n).astype(int)]
                data.append(np.array(list(strengths(x[:, select]))))
            change = data[0] - data[1]
            scores = [
                np.mean(
                    [v if str(center) in key else -v for key, v in zip(DISTANCE, change, strict=True)]
                )
                for center in lspe.GEOS
            ]
            yield [date, name, len(core), len(outer), n, *scores, 1 + sum(s > scores[2] for s in scores)]


if __name__ == "__main__":
    with data_file() as archive:
        save(
            OUT / "shadow_check.csv",
            "moon sample inner outer retained g1 g2 g3 g4 rank3",
            assess(archive),
        )
