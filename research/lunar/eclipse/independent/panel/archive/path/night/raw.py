"""Measure changes in the original short-period counts without resampling."""

import csv
import hashlib
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from obspy import read

HERE = Path(__file__).parent
CACHE = HERE / ".raw"
URL = "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA&sta=S15&cha=SHZ"


def fetch(t, station="S15"):
    prefix = "" if station == "S15" else f"{station}-"
    path = CACHE / f"{prefix}{t:%Y-%j}.mseed"
    if path.exists():
        return path
    radius = timedelta(hours=3)
    base = URL.replace("S15", station)
    url = f"{base}&starttime={(t - radius).isoformat()}&endtime={(t + radius).isoformat()}&format=miniseed"
    tmp = path.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--max-time", "90", "--retry", "3", url, "-o", tmp], check=True)
    if tmp.stat().st_size % 4096:
        raise ValueError(f"Truncated {tmp.name}")
    tmp.replace(path)
    return path


def fluctuations(stream, station):
    complete = 0
    rms, clean = [], []
    for tr in stream:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != (station, "SHZ", 53):
            raise ValueError(f"Unexpected data {tr.id}")
        blocks = tr.data[: len(tr) // 530 * 530].reshape(-1, 530)
        valid = blocks != -1
        complete += int(np.sum(np.all(valid, axis=1) & (np.ptp(blocks, axis=1) > 0)))
        adjacent = valid[:, 1:] & valid[:, :-1]
        d = np.where(adjacent, np.diff(blocks.astype(float), axis=1), 0)
        n = adjacent.sum(axis=1)
        peak = np.max(abs(d), axis=1)
        keep = (n >= 390) & (peak > 0)
        values = np.sqrt((d[keep] ** 2).sum(axis=1) / n[keep])
        rms.extend(values)
        clean.extend(values[peak[keep] <= 8])
    return complete, rms, clean


def measure(path):
    stream = read(str(path), format="MSEED") if path.stat().st_size else []
    complete, rms, _ = fluctuations(stream, "S15")
    return complete, len(rms), round(float(np.median(rms)), 9) if rms else None


def report(rows):
    anchor = datetime(1972, 2, 1)
    sites = [(datetime.fromisoformat(t), y) for t, _, n, y, _ in rows if n >= 1080]
    for a, b in [(1971, 1972), (1972, 1975), (1975, 1978)]:
        start = datetime(a, 4, 22) if a == 1972 else datetime(a, 1, 1)
        end = datetime(b, 4, 22) if b == 1972 else datetime(b, 1, 1)
        data = [(t, y) for t, y in sites if start <= t < end]
        if len(data) < 6:
            print(start.date(), "insufficient nights", len(data))
            continue
        x = [np.cos(2 * np.pi * (t - anchor).total_seconds() / (86400 * 365.2422)) for t, y in data]
        y = [np.log10(y) for t, y in data]
        print(start.date(), len(x), "nights", round(float(np.corrcoef(x, y)[0, 1]), 4))
    for start in [datetime(1971, 8, 1), datetime(1972, 1, 1)]:
        end = datetime(start.year, start.month + 3, 1)
        y = [y for t, y in sites if start <= t < end]
        print(start.date(), len(y), "nights", np.median(y) if len(y) >= 2 else "insufficient data")


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    rows = []
    for stamp in (HERE / "dates.csv").read_text().splitlines()[1:]:
        t = datetime.fromisoformat(stamp)
        path = fetch(t)
        complete, count, value = measure(path)
        rows.append((stamp, complete, count, value, hashlib.sha256(path.read_bytes()).hexdigest()))
    report(rows)
    with (HERE / "midnights.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "complete_blocks", "blocks", "median_rms", "sha256"])
        out.writerows(rows)
