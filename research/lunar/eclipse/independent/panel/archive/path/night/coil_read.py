"""Measure short-period calibration steps using the frozen command list in coil-plan.md."""

import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from hashlib import sha256

import numpy as np
from clock_io import HERE, rows, save
from obspy import UTCDateTime, read
from raw import URL
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.signal.windows import tukey

CACHE = HERE / ".raw" / "coil"
MANIFEST = "030b25109be0bfcdeeb604c0e86c96985cfa83d9f26706958bfea57bebc38f0a"
HZ = np.arange(257) * 53 / 512
BAND = (HZ >= 3) & (HZ < 8)
TAPER = tukey(106, 0.25)


def fetch(a, b):
    path = CACHE / f"pulse-{a:%Y-%j-%H%M%S}.mseed"
    if path.exists():
        return path
    start = (a - timedelta(seconds=15)).isoformat()
    end = (b + timedelta(seconds=15)).isoformat()
    tmp = path.with_suffix(".part")
    subprocess.run(
        [
            "curl",
            "-fsSL",
            "--max-time",
            "60",
            "--max-filesize",
            "180000",
            "--retry",
            "1",
            "--retry-delay",
            "3",
            f"{URL}&starttime={start}&endtime={end}&format=miniseed",
            "-o",
            tmp,
        ],
        check=True,
    )
    if tmp.stat().st_size % 4096:
        raise ValueError(f"Truncated {tmp.name}")
    tmp.replace(path)
    return path


def response(stream, receipt):
    parts = []
    for tr in stream:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(f"Unexpected data {tr.id}")
        t = tr.stats.starttime - UTCDateTime(receipt) + np.arange(len(tr)) / 53
        ok = (abs(t) <= 10) & (tr.data != -1)
        if ok.any():
            parts.append((tr.data, t, np.flatnonzero(ok)))
    if not parts:
        return ["absent", "", "", "", "", ""]
    median = np.median(np.concatenate([v[k] for v, _, k in parts]))
    peaks = [(v, t, k[abs(v[k] - median).argmax()]) for v, t, k in parts]
    data, time, index = max(peaks, key=lambda p: abs(p[0][p[2]] - median))
    peak = data[index] - median
    r = [time[index], peak]
    if abs(peak) <= 40:
        return ["small", *r, "", "", ""]
    slots = np.arange(len(data)) - index
    valid = (abs(slots) <= 1.25 * 53) & (data != -1)
    u, y = slots[valid], data[valid]
    if u.min() > -53 or u.max() < 53 or np.diff(u).max() > 2:
        return ["gap", *r, "", "", ""]
    grid = np.arange(-53, 54)
    values = (CubicSpline(u, y)(grid), np.interp(grid, u, y), PchipInterpolator(u, y)(grid))
    power = [np.sum(abs(np.fft.rfft(np.diff(v) * TAPER, n=512)[BAND]) ** 2) for v in values]
    return ["ok", *r, *np.log(power)]


def measure(row):
    a, b = [datetime.fromisoformat(row[k]) for k in ("first", "second")]
    path = fetch(a, b)
    digest = sha256(path.read_bytes()).hexdigest()
    stream = read(str(path), format="MSEED") if path.stat().st_size else []
    first, second = [response(stream, t) for t in (a, b)]
    status = "ok"
    if first[0] != "ok" or second[0] != "ok":
        status = "incomplete"
    elif first[2] * second[2] >= 0:
        status = "polarity"
    elif abs(first[2] + second[2]) > 10:
        status = "mismatch"
    return [row["midnight"], row["first"], row["second"], row["dt_h"], status, *first, *second, digest]


def main():
    if sha256((HERE / "coil_candidates.csv").read_bytes()).hexdigest() != MANIFEST:
        raise ValueError("Frozen command set changed")
    CACHE.mkdir(parents=True, exist_ok=True)
    labels = ["status", "delay", "peak", "cubic", "linear", "pchip"]
    steps = " ".join(f"{key}{i}" for i in (1, 2) for key in labels)
    with ThreadPoolExecutor(max_workers=4) as pool:
        save(
            "coil_steps.csv",
            f"midnight first second dt_h status {steps} sha256",
            pool.map(measure, rows("coil_candidates.csv")),
        )


if __name__ == "__main__":
    main()
