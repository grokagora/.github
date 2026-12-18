"""Rank motion in the two mid-period horizontal records during Apollo 15 EVA 2."""

import csv
import hashlib
import subprocess
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read

HERE = Path(__file__).resolve().parent
URL = "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA&sta=S15&cha=MH1,MH2,MHZ,ATT&starttime=1971-08-01T00:00:00&endtime=1971-08-01T23:59:59.999&format=miniseed"
SHA = "ceee9524215273472b6b82e8c9d519f3d517f3ef1c83a045f233ce0c851b8e78"
ZERO = UTCDateTime("1971-08-01")
START = 12 * 3600 + 45 * 60
STOP = 18 * 3600 + 6 * 60
VISITS = [(61785, 61941, 61843), (62850, 63006, 62910)]


def stamp(sec):
    return str(ZERO + int(sec))[11:19]


def source():
    path = HERE / ".raw" / "crew.mseed"
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "--max-time", "120", URL, "-o", path], check=True
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"{path.name} changed")
    return read(str(path), format="MSEED")


def pairs(stream, channel):
    (tr,) = stream.select(channel=channel)
    (att,) = stream.select(channel="ATT")
    ok = att.data > 0
    shift = (tr.stats.starttime - att.stats.starttime) * tr.stats.sampling_rate
    times = np.interp(np.arange(len(tr)), np.flatnonzero(ok) * 4 - shift, att.data[ok] - ZERO.timestamp)
    x = tr.data.astype(float)
    if (np.diff(times) < 0).any():
        raise ValueError("Nonmonotone clock")
    valid = (x > 0) & (x < 1023)
    use = valid[1:] & valid[:-1] & (np.diff(times) > 0.1) & (np.diff(times) < 0.2)
    return np.searchsorted(times, np.arange(START, STOP + 1)), np.where(use, np.abs(np.diff(x)), np.nan)


def windows(series, n):
    results = []
    for idx, delta in series:
        a, b = idx[:-n], idx[n:]
        parts = []
        for i in range(0, len(a), 1000):
            left = a[i : i + 1000, None]
            limit = b[i : i + 1000, None] - left - 1
            j = np.arange(max(1, limit.max()))
            span = np.where(j < limit, delta[left + j], np.nan)
            count = np.isfinite(span).sum(1)
            med = np.full(len(span), np.nan)
            med[count > 0] = np.nanmedian(span[count > 0], axis=1)
            parts.append(np.column_stack((med, count)))
        results.append(np.vstack(parts))
    return np.column_stack(results)


def score(data, n, minimum):
    a, p, b, q = data.T
    valid = np.minimum(p, q) * 10 >= n * minimum
    return np.where(valid, np.sqrt(a * b), np.nan)


def rank(values, i):
    return int(np.sum(values > values[i])) + 1 if np.isfinite(values[i]) else ""


def moving(y, n, minimum):
    centers = np.arange(len(y)) + START + n // 2
    good = np.isfinite(y)
    local = good & (centers >= 16 * 3600 + 55 * 60 + 15) & (centers < 18 * 3600 + 5 * 60 + 8)
    chosen = []
    for i in np.argsort(-y, kind="stable"):
        if not good[i] or any(abs(int(i) - k) < 60 for k in chosen):
            continue
        chosen.append(int(i))
        if len(chosen) == 5:
            break
    picks = [(f"peak{k}", i) for k, i in enumerate(chosen, 1)]
    for k, (begin, end, _) in enumerate(VISITS, 1):
        inside = np.flatnonzero(good & (centers >= begin) & (centers < end))
        i = inside[np.argmax(y[inside])] if len(inside) else None
        picks.append((f"visit{k}", i))
    for label, i in picks:
        values = [""] * 3 if i is None else [stamp(centers[i]), round(y[i], 6), rank(y, i)]
        local_rank = 1 + int(np.sum(y[local] > y[i])) if i is not None and local[i] else ""
        yield [n, minimum, label, *values, int(good.sum()), local_rank, int(local.sum())]


def pauses(y, z, minimum):
    before, center, after = z[:-30], y[20:-20], z[30:]
    denom = np.sqrt(before * after)
    ratio = np.divide(center, denom, out=np.full_like(center, np.nan), where=denom > 0)
    for k, (_, _, t) in enumerate(VISITS, 1):
        i = t - START - 25
        values = [round(x[i], 6) if np.isfinite(x[i]) else "" for x in (before, center, after, ratio)]
        yield [k, stamp(t), minimum, *values, rank(-ratio, i), int(np.isfinite(ratio).sum())]


def save(file, header, rows):
    with (HERE / file).open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(header.split())
        out.writerows(rows)


def main():
    stream = source()
    series = [pairs(stream, ch) for ch in ("MH1", "MH2")]
    data = {n: windows(series, n) for n in (10, 20, 30, 60)}
    peaks = []
    stops = []
    for minimum in (53, 33):
        measures = {n: score(d, n, minimum) for n, d in data.items()}
        for n in (10, 30, 60):
            peaks.extend(moving(measures[n], n, minimum))
        stops.extend(pauses(measures[10], measures[20], minimum))
    save(
        "horizontal.csv",
        "seconds minimum label center_utc geometric_mean rank eligible station_rank station_eligible",
        peaks,
    )
    save("pauses.csv", "visit center_utc minimum before center after ratio fall_rank eligible", stops)


if __name__ == "__main__":
    main()
