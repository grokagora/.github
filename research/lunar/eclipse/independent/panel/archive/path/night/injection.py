"""Measure Apollo 15 short-period calibration responses near each midnight."""

import csv
import hashlib
import itertools
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read

from heat import EPOCH, YEAR, corr
from raw import CACHE, URL
from receipts import commands

HERE = Path(__file__).resolve().parent


def command_pairs(limit):
    stamps = sorted(t for t, code, good, _ in commands(CACHE) if code == 3 and good)
    return [
        (a + (b - a) / 2, a, b)
        for a, b in itertools.pairwise(stamps)
        if 20 <= (b - a).total_seconds() <= limit
    ]


def fetch(a, b):
    path = CACHE / f"pulse-{a:%Y-%j-%H%M%S}.mseed"
    if path.exists():
        return path
    radius = timedelta(seconds=15)
    url = (
        f"{URL}&starttime={(a - radius).isoformat()}&endtime={(b + radius).isoformat()}&format=miniseed"
    )
    tmp = path.with_suffix(".part")
    subprocess.run(["curl", "-fsSL", "--max-time", "90", "--retry", "3", url, "-o", tmp], check=True)
    if tmp.stat().st_size % 4096:
        raise ValueError(f"Truncated {tmp.name}")
    tmp.replace(path)
    return path


def events(limit, hours):
    pairs = command_pairs(limit)
    with (HERE / "midnights.csv").open() as fp:
        for r in csv.DictReader(fp):
            t = datetime.fromisoformat(r["utc"])
            mid, a, b = min(pairs, key=lambda x: abs(x[0] - t))
            yield t, float(r["median_rms"]), a, b, abs(mid - t) <= timedelta(hours=hours)


def measure(traces, t):
    parts = []
    for tr in traces:
        if (tr.stats.station, tr.stats.channel, tr.stats.sampling_rate) != ("S15", "SHZ", 53):
            raise ValueError(f"Unexpected data {tr.id}")
        offset = tr.stats.starttime - UTCDateTime(t)
        times = offset + np.arange(len(tr)) / 53
        use = (tr.data != -1) & (abs(times) <= 10)
        parts.append(np.column_stack((times[use], tr.data[use])))
    if not parts or not sum(map(len, parts)):
        return None
    time, counts = np.vstack(parts).T
    values = counts - np.median(counts)
    i = abs(values).argmax()
    close = abs(time - time[i]) <= 1 + 1e-8
    return (
        round(time[i], 5),
        round(values[i], 2),
        int(close.sum()),
        round(np.linalg.norm(values[close]), 6),
    )


def observe(event):
    t, y, a, b, use = event
    row = [t.isoformat(), y, a.isoformat(), b.isoformat()]
    if not use:
        return [*row, "distant", *([""] * 9)]
    path = fetch(a, b)
    traces = read(str(path), format="MSEED") if path.stat().st_size else []
    first, last = measure(traces, a), measure(traces, b)
    if first is None or last is None:
        status = "missing"
    elif min(first[2], last[2]) < 0.75 * 107:
        status = "coverage"
    elif min(abs(first[1]), abs(last[1])) <= 40:
        status = "small"
    elif first[1] * last[1] >= 0:
        status = "polarity"
    else:
        status = "ok"
    return [
        *row,
        status,
        *(first or [""] * 4),
        *(last or [""] * 4),
        hashlib.sha256(path.read_bytes()).hexdigest(),
    ]


def report(rows):
    used = [r for r in rows if r[4] == "ok"]
    t = np.array([(datetime.fromisoformat(r[0]) - EPOCH).total_seconds() / 86400 for r in used])
    x = np.cos(2 * np.pi * t / YEAR)
    noise = np.log([r[1] for r in used])
    print("n", len(used), "baseline r", corr(x, noise))
    for label, i in [("peak", 6), ("rss", 8)]:
        response = np.log([(abs(r[i]) + abs(r[i + 4])) / 2 for r in used])
        print(
            label,
            "vs February, vs noise, noise/response vs February",
            corr(x, response),
            corr(noise, response),
            corr(x, noise - response),
        )
        print("log slopes", *[np.polyfit(x, z, 1)[0] for z in (noise, response, noise - response)])


def run(limit, hours, filename):
    with ThreadPoolExecutor(3) as pool:
        rows = list(pool.map(observe, events(limit, hours)))
    with (HERE / filename).open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "utc",
                "rms",
                "first",
                "second",
                "status",
                "delay1",
                "peak1",
                "n1",
                "rss1",
                "delay2",
                "peak2",
                "n2",
                "rss2",
                "sha256",
            ]
        )
        out.writerows(rows)
    report(rows)


if __name__ == "__main__":
    run(120, 48, "injections.csv")
    run(600, 168, "extended.csv")
