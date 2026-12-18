"""Compare the Apollo 15 cell plate during eclipse, crew inspection and amplifier shutdown."""

import argparse
import csv
import gzip
import io
import math
import sys
import urllib.request
from bisect import bisect_left
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent
sys.path.insert(0, str(ARCHIVE / "last"))
import last

CHANNELS = {84: "AX4", 26: "AX5", 41: "AX6", 30: "AX2"}


def read(path, date):
    samples = {name: [] for name in CHANNELS.values()}
    with gzip.open(path, "rt") as fp:
        for r in csv.DictReader(fp):
            if r["date"] == date and r["site"] == "15" and r["channel"] in samples:
                samples[r["channel"]].append(
                    (datetime.fromisoformat(r["utc"].rstrip("Z")), int(r["count"]))
                )
    return samples


def controls(tape):
    if tape:
        data = tape.read_bytes()
    else:
        with urllib.request.urlopen(last.URL, timeout=90) as fp:
            data = fp.read()
    rows = last.decode(data)[15]
    (off,) = [f for f in rows if f.word(46) == ((0o31 << 1) | 1)]
    yield ["shutdown", off.utc(), "command", "031"]
    for row in rows:
        if row.count in CHANNELS and -1200000 <= row.ms - off.ms < 1200000:
            yield ["shutdown", row.utc(), CHANNELS[row.count], row.word(33)]
    april = read(ARCHIVE / "work.csv.gz", "1977-04-04")
    anchor = next(t for t, x in april["AX2"] if x == 91)
    for t, ch, v in sorted((t, ch, v) for ch, values in april.items() for t, v in values):
        if -23 <= (t - anchor).total_seconds() <= 225:
            yield ["eclipse", t.isoformat(timespec="milliseconds") + "Z", ch, v]


def interpolate(series, t):
    j = bisect_left(series, (t,))
    a, x = series[j - 1]
    b, y = series[j]
    if not a <= t <= b or (b - a).total_seconds() > 56:
        raise ValueError(f"Uncovered light sample at {t}")
    return x + (y - x) * (t - a) / (b - a)


def eclipse(plate, light, lower):
    groups = [[], []]
    for (a, x), (b, y) in pairwise(plate):
        dt = (b - a).total_seconds()
        if min(x, y) < lower or max(x, y) >= 255 or not 53 <= dt <= 56:
            continue
        mid = a + (b - a) / 2
        if not 17 <= mid.hour < 23:
            continue
        groups[int(mid.hour >= 20)].append(((y - x) / dt, interpolate(light, mid)))
    return [(len(group), mean(v for v, _ in group), mean(l for _, l in group)) for group in groups]


def models():
    date = "1971-08-06"
    plate = read(ARCHIVE / "temperatures.csv.gz", date)["AX2"]
    solar = read(ARCHIVE.parents[1] / "optical-raw.csv.gz", date)
    with (ARCHIVE / "traverse" / "hadley-detail.csv").open() as fp:
        visit = [
            (datetime.fromisoformat(r["utc"]), r["channel"], int(r["count"]))
            for r in csv.DictReader(fp)
            if r["channel"] in CHANNELS.values()
        ]
    low1, low2 = [t for t, ch, n in visit if ch != "AX2" and n <= 1]
    (_, base), (start, first), (peak, high), (following, recovered) = [
        (t, n) for t, ch, n in visit if ch == "AX2" and -56 < (t - low1).total_seconds() < 114
    ]
    left, right = [
        (t - start).total_seconds()
        for t, ch, n in visit
        if ch == "AX4" and abs((t - start).total_seconds()) < 35
    ]
    T = (peak - start).total_seconds()
    tau = (following - peak).total_seconds() / math.log((high - base) / (recovered - base))
    for ch in ["AX4", "AX5", "AX6"]:
        daylight = int(median(n for t, k, n in visit if k == ch and t < low1))
        for lower in [235, 225, 215, 200]:
            (ni, ri, li), (no, ro, lo) = eclipse(plate, solar[ch], lower)
            gain = (ri - ro) * daylight / (lo - li)
            for decay in [math.inf, 1000, tau, 120]:
                if math.isinf(decay):
                    a, b = (base - first) / gain, (high - first) / gain
                else:
                    a = decay * math.log1p((base - first) / (gain * decay))
                    b = decay * math.log1p(
                        ((high - base) * math.exp(T / decay) - (first - base)) / (gain * decay)
                    )
                fits = (
                    left < a <= (low1 - start).total_seconds()
                    and (low2 - start).total_seconds() <= b < right
                )
                yield [
                    ch,
                    lower,
                    ni,
                    no,
                    round(ri, 6),
                    round(ro, 6),
                    round(li, 3),
                    round(lo, 3),
                    daylight,
                    round(gain, 6),
                    round(gain * (low2 - low1).total_seconds(), 3),
                    round(decay, 3),
                    round(a, 3),
                    round(b, 3),
                    round(b - a, 3),
                    int(fits),
                ]


def save(path, header, rows, check):
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(header.split())
    out.writerows(rows)
    data = buf.getvalue().encode()
    if not check:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"Changed result for {path.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tape", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save(HERE / "cutoff.csv", "event utc channel reading", controls(args.tape), args.check)
    save(
        HERE / "shade.csv",
        "cell min_count n_in n_out rate_in rate_out light_in light_out baseline gain nine_s tau_s begin_s end_s duration_s fits_light",
        models(),
        args.check,
    )
