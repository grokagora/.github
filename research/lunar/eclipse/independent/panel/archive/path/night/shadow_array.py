"""Check whether the varying inter-geophone delays track distance during eclipse."""

import csv
import gzip

import numpy as np
from clock_io import save
from ground_waves import DT, MID, N, correlate, mask, rms
from shadow_wave import BASE, OUT, data_file, lspe, pair, traces

DISTANCE = {"12": 100.0, "13": 57.5, "14": 96.3, "23": 56.4, "24": 99.4, "34": 56.9}
ECLIPSES = {"1976-11-06", "1977-04-04"}


def curves(x):
    taper = np.hanning(N)
    z = np.fft.rfft((x - x.mean(axis=2, keepdims=True)) * taper)[:, :, MID]
    a, b = z / np.maximum(abs(z), 1e-100)
    scale = np.sqrt(2e6 * MID.sum() / (N * np.sum(taper**2)))
    return np.array(
        [
            correlate(a, b),
            correlate(a, np.roll(b, 5, axis=0)),
            correlate(scale * z[0], scale * z[1]),
            correlate(scale * z[0], scale * np.roll(z[1], 5, axis=0)),
        ]
    )


def extract(archive):
    with gzip.open(BASE / "lspe-wave-hours.csv.gz", "rt") as inp:
        digests = {(r["hour"], r["geo"]): r["sha256"] for r in csv.DictReader(inp)}
    all_pairs = {}
    coverage = []
    for moon in lspe.moons():
        date = moon.date().isoformat()
        data = {h: traces(archive, h, digests, (1, 2, 3, 4)) for h in lspe.hours(moon)}
        for key in DISTANCE:
            times, pieces = [], []
            for h, blocks in data.items():
                t, x = pair(blocks, tuple(map(int, key)))
                times.append(t + (h - moon).total_seconds())
                pieces.append(x)
            abs_h = np.abs(np.concatenate(times) / 3600)
            x = np.concatenate(pieces, axis=1)
            core = abs_h < 2
            outer = (abs_h >= 3) & (abs_h < 6)
            c = core.sum() * DT * N / 14400
            o = outer.sum() * DT * N / 21600
            coverage.append([date, key, core.sum(), outer.sum(), c, o])
            if min(c, o) < 0.75:
                continue
            all_pairs[date, key] = (curves(x[:, core]), curves(x[:, outer]))
        del data
    save(
        OUT / "shadow_array_coverage.csv",
        "moon pair inner outer inner_fraction outer_fraction",
        coverage,
    )
    return all_pairs


def assessment(data):
    for (date, key), (inner, outer) in data.items():
        ref = np.mean(
            [v[1][0] for (t, k), v in data.items() if k == key and t not in ECLIPSES and t != date],
            axis=0,
        )
        short = DISTANCE[key] < 75
        for match, delay in (("predicted", 1.4 if short else 2.4), ("swapped", 2.4 if short else 1.4)):
            keep = mask(delay)
            ref_norm = np.linalg.norm(ref[keep])
            for i, case in enumerate(("phase", "shift", "raw", "raw_shift")):
                c = inner[i, keep]
                o = outer[i, keep]
                projected = (c - o) @ ref[keep] / ref_norm
                yield [
                    date,
                    key,
                    DISTANCE[key],
                    match,
                    case,
                    delay,
                    rms(c),
                    rms(o),
                    rms(c) - rms(o),
                    projected,
                ]


def pool(records):
    for date in sorted({r[0] for r in records}):
        for label, keys in (
            ("follow", {"12", "13", "14", "23", "24"}),
            ("near", {"13", "23"}),
            ("far", {"12", "14", "24"}),
        ):
            for method in ("phase", "shift", "raw", "raw_shift"):
                values = []
                for region in ("predicted", "swapped"):
                    sample = [
                        r[8:]
                        for r in records
                        if r[0] == date and r[1] in keys and r[4] == method and r[3] == region
                    ]
                    if len(sample) != len(keys):
                        raise ValueError(f"Unpaired measurements at {date}")
                    values.append(np.mean(sample, axis=0))
                yield [date, label, method, *values[0], *values[1], *(values[0] - values[1])]


if __name__ == "__main__":
    with data_file() as archive:
        data = extract(archive)
    results = list(assessment(data))
    save(
        OUT / "shadow_array.csv",
        "moon pair meters region method seconds inner outer change projection",
        results,
    )
    save(
        OUT / "shadow_array_average.csv",
        "moon group method change projection swap_change swap_projection distance_change distance_projection",
        pool(results),
    )
