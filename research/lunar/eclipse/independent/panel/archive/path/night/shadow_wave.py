"""Look for changes in the known G3 to G4 delay during two Apollo 17 eclipses."""

import csv
import gzip
import io
import sys
import tempfile
import zipfile
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import HERE, rows, save
from ground_waves import DT, HIGH, LAG, MID, WINDOWS, N, correlate, mask, rms
from obspy import read

BASE = HERE.parents[3]
sys.path.insert(0, str(BASE))
import lspe_wave as lspe

OUT = Path(__file__).resolve().parent
TARGET = mask(1.4)


def traces(archive, h, digests, geos):
    data = {}
    for g in geos:
        path = lspe.name(h, g)
        raw = archive.read(path)
        if sha256(raw).hexdigest() != digests[h.isoformat(), str(g)]:
            raise ValueError(f"{path} changed")
        (trace,) = read(io.BytesIO(raw), format="MSEED")
        start = (trace.stats.starttime.datetime - h).total_seconds()
        if start not in (0, 0.5, 1) or abs(trace.stats.delta - DT) > 1e-8:
            raise ValueError(path)
        offset = round((4.8 - start) / DT)
        x = trace.data[offset : offset + 176 * N].astype(float).reshape(176, N)
        idx = np.arange(1, N)
        last = np.maximum.accumulate(np.where(np.diff(x) != 0, idx, 0), axis=1)
        run = np.where(np.isfinite(x).all(axis=1), (idx - last).max(axis=1) + 1, N)
        data[g] = (x, run, start)
    return data


def pair(traces, geos):
    data = [traces[g] for g in geos]
    if len({d[2] for d in data}) != 1:
        raise ValueError("Mismatched sampling grids")
    good = np.maximum.reduce([d[1] for d in data]) * DT < 2
    times = 4.8 + (np.arange(176) + 0.5) * N * DT
    return times[good], np.stack([item[0][good] for item in data])


def profiles(x):
    taper = np.hanning(N)
    z = np.fft.rfft((x - x.mean(axis=2, keepdims=True)) * taper)
    scale = 2e6 / (N * np.sum(taper**2))
    powers = [np.median(np.sum(abs(z[:, :, k]) ** 2, axis=2) * scale, axis=1) for k in (MID, HIGH)]
    u = z[:, :, MID]
    a, b = u / np.maximum(abs(u), 1e-100)
    return np.concatenate(powers), correlate(a, b), correlate(a, np.roll(b, 5, axis=0))


def metrics(x, ref):
    odd = (x - np.roll(x[::-1], 1)) / 2
    coef = (x[TARGET] @ ref[TARGET]) / (ref[TARGET] @ ref[TARGET])
    return np.array(
        [
            *[rms(x[mask(k)]) for k in WINDOWS.values()],
            x[N // 2],
            coef,
            rms(x[TARGET & (LAG < 0)]),
            rms(x[TARGET & (LAG > 0)]),
            rms(odd[TARGET]),
        ]
    )


def analyze(archive, ref):
    with gzip.open(BASE / "lspe-wave-hours.csv.gz", "rt") as inp:
        digests = {(r["hour"], r["geo"]): r["sha256"] for r in csv.DictReader(inp)}
    curves = {}
    coverage, levels, changes = [], [], []
    for moon in lspe.moons():
        date = moon.date().isoformat()
        times, data = [], []
        for h in lspe.hours(moon):
            t, x = pair(traces(archive, h, digests, (3, 4)), (3, 4))
            times.append(t + (h - moon).total_seconds())
            data.append(x)
        abs_h = np.abs(np.concatenate(times) / 3600)
        x = np.concatenate(data, axis=1)
        core = abs_h < 2
        outer = (abs_h >= 3) & (abs_h < 6)
        c = core.sum() * DT * N / 14400
        o = outer.sum() * DT * N / 21600
        coverage.append([date, core.sum(), outer.sum(), c, o])
        if min(c, o) < 0.75:
            continue
        stats = []
        for label, valid in (("inner", core), ("outer", outer)):
            powers, real, shift = profiles(x[:, valid])
            mid, high = np.sqrt(np.prod(powers.reshape(2, 2), axis=1))
            curves[date + "_" + label] = real
            curves[date + "_" + label + "_shift"] = shift
            for alignment, z in (("aligned", real), ("shift", shift)):
                levels.append([date, label, alignment, *powers, mid, high, mid / high, *metrics(z, ref)])
            stats.append((np.log([mid, high, mid / high]), metrics(real, ref), metrics(shift, ref)))
        power, a, b = [i - j for i, j in zip(*stats, strict=True)]
        changes.append([date, *np.exp(power), *a, *b])
    cols = "arrival near far zero projection neg pos odd"
    save(OUT / "shadow_wave_coverage.csv", "moon inner outer inner_fraction outer_fraction", coverage)
    save(
        OUT / "shadow_wave_levels.csv",
        "moon region timing mid3 mid4 high3 high4 mid high ratio " + cols,
        levels,
    )
    save(
        OUT / "shadow_wave_change.csv",
        "moon mid high ratio " + cols + " " + " ".join("shift_" + k for k in cols.split()),
        changes,
    )
    save(
        OUT / "shadow_wave_lags.csv",
        "seconds " + " ".join(curves),
        zip(LAG, *curves.values(), strict=True),
    )


@contextmanager
def data_file():
    source = [
        (int(r["start"]), int(r["stop_exclusive"]), r["sha256"])
        for r in rows(BASE / "lspe-wave-ranges.csv")
    ]
    with tempfile.TemporaryFile() as f:
        if lspe.download(BASE / ".raw", f) != source:
            raise ValueError("LSPE archive changed")
        with zipfile.ZipFile(f) as archive:
            yield archive


if __name__ == "__main__":
    ref = np.array([float(r["all"]) for r in rows("ground_lags.csv")])
    with data_file() as archive:
        analyze(archive, ref)
