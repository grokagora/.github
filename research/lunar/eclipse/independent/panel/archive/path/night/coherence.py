"""Measure synchronization with Apollo 15 SHZ at each channel's native sample rate."""

import argparse
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import data, rows, save
from obspy import UTCDateTime, read
from spectrum import slope

AXES = ("MHZ", "MH1", "MH2")
HZ = np.arange(33) * 53 / 512
BANDS = {"low": (HZ >= 0.2) & (HZ < 2), "upper": (HZ >= 2) & (HZ < 3.3125)}


def recording(path, center, digest, channels, location, rate):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name} digest")
    traces = read(str(path), format="MSEED").sort()
    if {t.stats.channel for t in traces} != set(channels):
        raise ValueError(f"{path.name} channel set")
    end = {}
    for trace in traces:
        s = trace.stats
        if (s.network, s.station, s.location, s.sampling_rate) != ("XA", "S15", location, rate):
            raise ValueError(f"{path.name} unexpected {trace.id} or sample rate")
        if s.channel in end and s.starttime <= end[s.channel]:
            raise ValueError(f"{path.name} overlapping traces")
        if s.starttime < center - 10800 - 1 / rate or s.endtime > center + 10800 + 1 / rate:
            raise ValueError(f"{path.name} outside requested window")
        end[s.channel] = s.endtime
    return traces


def pairs(short, long):
    for u in short:
        for v in long:
            # Start SHZ at the sample immediately at or before the first matching MH slot.
            offset = int(np.floor((v.stats.starttime - u.stats.starttime) * 53))
            j = max(0, (-offset + 7) // 8)
            i = offset + 8 * j
            n = min((len(u) - i) // 512, (len(v) - j) // 64)
            if n < 1:
                continue
            s = u.data[i : i + 512 * n].astype(float).reshape(-1, 512)
            m = v.data[j : j + 64 * n].astype(float).reshape(-1, 64)
            valid = s >= 0
            d = np.diff(s)
            d[~(valid[:, 1:] & valid[:, :-1])] = 0
            keep = (
                (valid[:, :32].sum(1) == 28)
                & (valid[:, 32:] == valid[:, :-32]).all(1)
                & (s.min(1) == -1)
                & (m.min(1) >= 0)
                & (abs(np.diff(m)).max(1) <= 8)
                & (abs(d).max(1) <= 8)
            )
            yield s[keep], m[keep]


def coefficients(x):
    # Repeated missing slots equal -1 in every cycle and subtract to exactly zero.
    cycles = x.reshape(len(x), 8, -1)
    residual = cycles - cycles.mean(1, keepdims=True)
    return np.fft.rfft(residual.reshape(x.shape) * np.hanning(x.shape[1]), axis=1)[:, :33]


def cross(u, v):
    den = np.sqrt(np.sum(abs(u) ** 2, axis=0) * np.sum(abs(v) ** 2, axis=0))
    if (den <= 0).any():
        raise ValueError("Constant frequency bin")
    paired = (u * v.conj()).sum(0) / den
    shifted = (u * np.roll(v.conj(), 5, axis=0)).sum(0) / den
    return paired, shifted


def power_fits(sync, output):
    records = [r for r in rows("power_dates.csv") if r["screen"] == "all"]
    if [r["utc"] for r in records] != [r["utc"] for r in data]:
        raise ValueError("Band powers do not match the midnight dates")
    s = np.array([sync[r["utc"]] for r in records])
    x, mid, ratio = np.array([[float(r[k]) for k in ("feb_cos", "mid", "ratio")] for r in records]).T
    rms = np.array([float(r["median_rms"]) for r in data])
    fits = []
    for label, keep in [
        ("all", np.ones_like(s, dtype=bool)),
        ("below_1pct", s < 0.01),
        ("bottom_75pct", s < np.quantile(s, 0.75)),
        ("bottom_half", s < np.median(s)),
    ]:
        effects = [100 * np.expm1(2 * slope(x[keep], np.log(y[keep]))) for y in (rms, mid, ratio)]
        fits.append([label, keep.sum(), *effects])
    save(output / "coherence_power.csv", "screen nights rms_pct power_3_8_pct ratio_pct", fits)


def analyze(cache, output):
    comp = defaultdict(list)
    for r in rows("components.csv"):
        comp[r["utc"]].append(r)
    if len(data) != 76 or len(comp) != 76 or set(comp) != {r["utc"] for r in data}:
        raise ValueError("Expected 76 distinct midnight dates")
    result, groups, sync = [], defaultdict(list), {}
    for row in data:
        utc = row["utc"]
        t = datetime.fromisoformat(utc)
        x = np.cos(2 * np.pi * (t - datetime(1972, 2, 1)).total_seconds() / (86400 * 365.2422))
        if sorted(r["channel"] for r in comp[utc]) != sorted(AXES):
            raise ValueError(f"Missing or duplicated axis at {utc}")
        ((mode, digest),) = {(r["mode"], r["sha256"]) for r in comp[utc]}
        center = UTCDateTime(utc)
        a = recording(cache / f"{t:%Y-%j}.mseed", center, row["sha256"], ("SHZ",), "", 53)
        b = recording(cache / f"axes-{t:%Y-%j}.mseed", center, digest, AXES, mode, 6.625)
        for ch in AXES:
            blocks = list(pairs(a, b.select(channel=ch)))
            s, m = (np.vstack(part) for part in zip(*blocks, strict=True))
            if len(s) < 1080:
                raise ValueError(f"Low paired coverage at {utc} on {ch}")
            paired, shifted = cross(coefficients(s), coefficients(m))
            for band, k in BANDS.items():
                y, z = (np.mean(abs(c[k]) ** 2) for c in (paired, shifted))
                result.append([utc, x, mode, ch, len(s), band, y, z])
                groups[mode, ch, band].append((utc, x, y, z))
                if ch == "MHZ" and band == "low":
                    sync[utc] = y
    save(output / "coherence.csv", "utc feb mode channel pairs band aligned shifted", result)
    summary = []
    for key, group in sorted(groups.items()):
        dates, x, y, z = map(np.array, zip(*group, strict=True))
        summary.append(
            [
                *key,
                len(x),
                np.sum(y > z),
                np.median(y),
                np.median(z),
                np.corrcoef(x, np.log(y))[0, 1],
                dates[np.argmax(y)],
                np.max(y),
            ]
        )
    save(
        output / "coherence_fits.csv",
        "mode channel band nights above paired shifted r_log peak_utc max",
        summary,
    )
    power_fits(sync, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    analyze(args.cache, Path(__file__).resolve().parent)
