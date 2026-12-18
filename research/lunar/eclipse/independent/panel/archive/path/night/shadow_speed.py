"""Look for a shared speed across the six pairs after masking thermal candidates."""

import csv
import gzip

import numpy as np
from clock_io import rows, save
from ground_waves import DT, MID, N, correlate, mask
from shadow_array import DISTANCE
from shadow_wave import BASE, data_file, lspe, pair, traces
from thermal_sources import catalog

SPEEDS = np.arange(25, 70.5, 0.5)


def profiles(x, indices):
    s = x[:, indices]
    z = np.fft.rfft((s - s.mean(axis=2, keepdims=True)) * np.hanning(N))[:, :, MID]
    u = z / np.maximum(abs(z), 1e-100)
    for key in DISTANCE:
        a, b = [u[int(k) - 1] for k in key]
        yield [correlate(a, b), correlate(a, np.roll(b, 5, axis=0))]


def measurements(t, x, keep):
    parts = [
        np.flatnonzero(keep & pick) for pick in (abs(t) < 7200, (abs(t) >= 10800) & (abs(t) < 21600))
    ]
    n = min(map(len, parts))
    chosen = [i[np.floor((np.arange(n) + 0.5) * len(i) / n).astype(int)] for i in parts]
    curves = np.array([list(profiles(x, index)) for index in chosen])
    return n, curves


def changes(z, region):
    # First dimension distinguishes the central interval and its reference hours.
    a, b = np.sqrt(np.mean(z[..., region] ** 2, axis=-1))
    return a - b


def analyze(archive):
    events = catalog()
    with gzip.open(BASE / "lspe-wave-hours.csv.gz", "rt") as inp:
        digests = {(r["hour"], r["geo"]): r["sha256"] for r in csv.DictReader(inp)}
    active = {r["moon"] for r in rows("shadow_wave_change.csv")}
    detail, scan, summary = [], [], []
    for moon in lspe.moons():
        date = moon.date().isoformat()
        if date not in active:
            continue
        chunks = [pair(traces(archive, h, digests, lspe.GEOS), lspe.GEOS) for h in lspe.hours(moon)]
        t = np.concatenate(
            [
                times + (h - moon).total_seconds()
                for h, (times, _) in zip(lspe.hours(moon), chunks, strict=True)
            ]
        )
        x = np.concatenate([chunk[1] for chunk in chunks], axis=1)
        for screen, groups in (
            ("none", ()),
            ("module", ("module",)),
            ("all", ("module", "other", "rock")),
        ):
            keep = np.ones(len(t), bool)
            for key in groups:
                for event in events[key]:
                    d = (event - moon).total_seconds()
                    if abs(d) < 7 * 3600:
                        keep &= (t + N * DT / 2 < d - 120) | (t - N * DT / 2 > d + 360)
            n, curves = measurements(t, x, keep)
            per_pair = []
            for (key, distance), z in zip(DISTANCE.items(), curves.transpose(1, 0, 2, 3), strict=True):
                a, b = (changes(z, mask(lag)) for lag in (1.4, 2.4))
                pred, swap = (a, b) if distance < 75 else (b, a)
                detail.append([date, screen, key, n, *pred, *swap, *(pred - swap)])
                per_pair.append([changes(z, mask(distance / v)) for v in SPEEDS])
            profile = np.mean(per_pair, axis=0)
            scan.extend([date, screen, v, *s] for v, s in zip(SPEEDS, profile, strict=True))
            best = profile.argmax(axis=0)
            delta = np.mean([r[-2:] for r in detail[-6:]], axis=0)
            summary.append([date, screen, n, *delta, *SPEEDS[best], *profile.max(axis=0)])
    save(
        "shadow_speed_pairs.csv",
        "moon screen pair segments predicted pred_shift swapped swap_shift difference diff_shift",
        detail,
    )
    save("shadow_speed_scan.csv", "moon screen mps change shifted", scan)
    save(
        "shadow_speed.csv",
        "moon screen segments difference diff_shift best_mps shifted_mps best_change shifted_change",
        summary,
    )


if __name__ == "__main__":
    with data_file() as archive:
        analyze(archive)
