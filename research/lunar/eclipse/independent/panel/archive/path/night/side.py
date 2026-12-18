"""Test whether the eight-minute station cycle follows a thermometer in Apollo 15's ion detector."""

import argparse
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import frames, read, save
from shunt import peak, scans

HERE = Path(__file__).resolve().parent


def decode(data, center):
    f = np.frombuffer(data, ">u4", offset=32).reshape(-1, 24)
    ok = (((f[:, 1] >> 21) & 7) == 2) & (f[:, 0] >> 31 == 0)
    ok &= (((f[:, 1] >> 17) & 1) == 1) & (f[:, 2] >> 8 == 0xE241D9)
    f = f[ok].astype(np.int64)
    base = round((center - datetime(center.year - 1, 12, 31)).total_seconds() * 1000)
    t = ((f[:, 0] << 4) | (f[:, 1] >> 28)) - base
    return np.column_stack(
        (
            t,
            f[:, 1] >> 24 & 15,
            f[:, 2] >> 1 & 127,
            f[:, 12] & 1023,
            f[:, 6] & 127,
            f[:, 12] >> 22,
            f[:, 17] >> 22,
        )
    )


def harmonic(t, y, p, width):
    w = 2 * np.pi * t / (p * 1000)
    mid = np.median(y)
    y = np.clip(y, mid - width, mid + width)
    design = np.column_stack([np.ones(t.shape), t / 1e6, np.cos(w), np.sin(w)])
    return complex(*np.linalg.lstsq(design, y, rcond=None)[0][-2:])


def fold(t, y, period, ref, width):
    # A cycle runs from one predicted shunt minimum to the next.
    phase = (t / (period * 1000) - np.angle(ref) / (2 * np.pi) + 0.5) % 1
    bins = np.floor(24 * phase).astype(int)
    z = np.clip(y - np.median(y), -width, width)
    return np.bincount(bins, z - z.mean(), minlength=24) / np.bincount(bins, minlength=24)


def measure(tag, stamp, sources):
    import work

    center = datetime.fromisoformat(stamp)
    raw = []
    data = []
    for src, cache in sources:
        raw.append(decode(work.load(src, cache), center))
        data.append(frames(cache, dict(src, utc=stamp)))
    rms, b = scans(np.vstack(data))
    times = b[:, [7, 43], 0]
    z = b[:, [7, 43], 3]
    period, _ = peak(times, z)
    ref = harmonic(times.ravel(), z.ravel(), period, 22)
    delta = np.diff(np.percentile(z, [25, 75]))[0]
    a = np.vstack(raw)
    a = a[(abs(a[:, 0]) < 10800000) & (a[:, 2] % 2 == 0)]
    a = np.unique(a, axis=0)
    dt = np.diff(a[:, 0])
    pairs = (dt >= 1180) & (dt <= 1240) & (np.diff(a[:, 1]) == 0) & (np.diff(a[:, 4]) % 128 == 1)
    a = a[1:-1][pairs[1:] & pairs[:-1]]
    folded = [fold(times.ravel(), z.ravel(), period, ref, 22)]
    signals = []
    sizes = []
    for slot in [2, 4, 6, 11, 12, 22]:
        rows = a[a[:, 4] % 32 == slot]
        sizes.append(len(rows))
        signals.append(harmonic(rows[:, 0], rows[:, 5], period, 5))
        folded.append(fold(rows[:, 0], rows[:, 5], period, ref, 5))
    lag = np.angle(signals[3] / ref) * period / (2 * np.pi)
    return [
        tag,
        stamp,
        len(rms),
        min(sizes),
        period,
        round(abs(ref), 5),
        delta,
        *np.round(np.abs(signals), 5),
        round(lag, 2),
    ], np.array(folded)


def utc(origin, ms):
    return (origin + timedelta(milliseconds=int(ms))).isoformat(timespec="milliseconds")


def commands(a, expected):
    codes = a[:, 6]
    found = a[np.isin(codes, [2 * k + 1 for k in expected])]
    if list(found[:, 6] >> 1) != list(expected):
        raise ValueError("Check accepted command sequence")
    return found[:, 0]


def cutoff(a, origin):
    start, stop = commands(a, [0o53, 0o54])
    use = (a[:, 0] >= start - 1800000) & (a[:, 0] < stop + 1800000)
    a = a[use]
    if len(np.unique(a[:, 1])) != 1:
        raise ValueError("Check receiver overlap")
    near = a[(abs(a[:, 0] - start) <= 3000) & (a[:, 2] % 2 == 0)]
    if not np.array_equal(near[:, 4], [88, 89, 0, 0, 0]):
        raise ValueError("Check last SIDE counter")
    for mode, r in [
        ("operating", a[a[:, 0] < start]),
        ("standby", a[(a[:, 0] >= start) & (a[:, 0] < stop)]),
        ("off", a[a[:, 0] >= stop]),
    ]:
        z = r[np.isin(r[:, 2], [8, 44]), 3]
        ab = r[r[:, 2] == 14, 3]
        c = r[r[:, 2] % 2 == 0, 4]
        yield [
            mode,
            utc(origin, r[0, 0]),
            utc(origin, r[-1, 0]),
            len(c),
            c[0],
            c[-1],
            np.count_nonzero(c),
            np.median(ab),
            len(z),
            *np.percentile(z, [5, 50, 95]),
        ]


def standby(a, origin):
    tests = [
        ("LSM", 0o43, 0o44, 0),
        ("SIDE", 0o53, 0o54, 5.18),
        ("SWS", 0o46, 0o50, 3.79),
        ("HFE", 0o56, 0o57, 4.34),
    ]
    bounds = commands(a, [k for _, i, j, _ in tests for k in [i, j]])
    s = a[np.isin(a[:, 2], [8, 44])]
    s = s[(s[:, 0] >= bounds[0] - 60000) & (s[:, 0] < bounds[-1] + 60000)]
    if len(np.unique(s[:, 1])) != 1:
        raise ValueError("Check receiver overlap")
    phase = np.searchsorted(bounds, s[:, 0])
    base = np.median(s[phase % 2 == 0, 3])
    for n, (name, on, off, watts) in enumerate(tests):
        values = s[phase == 2 * n + 1, 3]
        if len(values) != 2:
            raise ValueError("Check standby readings")
        delta = np.median(values) - base
        local = np.median(s[np.isin(phase, [2 * n, 2 * n + 2]), 3])
        yield [
            name,
            f"{on:03o}",
            utc(origin, bounds[n * 2]),
            f"{off:03o}",
            utc(origin, bounds[n * 2 + 1]),
            watts,
            base,
            *values,
            delta,
            round(4 * delta / watts, 3) if watts else "",
            local,
            round(4 * (np.median(values) - local) / watts, 3) if watts else "",
        ]


def operations(tapes, cache, check):
    import work

    off, test = [r for r in tapes if r["begin"].startswith("1977-03")]
    shutdown = datetime(1977, 3, 12, 16, 7)
    a = decode(work.load(off, cache), shutdown)
    fields = [
        "mode",
        "from_utc",
        "through_utc",
        "side_n",
        "first_counter",
        "last_counter",
        "nonzero",
        "ab5",
        "ae5_n",
        "p05",
        "median",
        "p95",
    ]
    save(HERE / "side_cutoff.csv", fields, cutoff(a[abs(a[:, 0]) < 2000000], shutdown), check)
    origin = datetime(1977, 3, 14, 23, 30)
    a = decode(work.load(test, cache), origin)
    fields = [
        "experiment",
        "standby",
        "standby_utc",
        "off",
        "off_utc",
        "reserve_drop_w",
        "baseline",
        "ae5_a",
        "ae5_b",
        "step",
        "per_4w",
        "local_baseline",
        "local_per_4w",
    ]
    save(HERE / "side_power.csv", fields, standby(a[abs(a[:, 0]) < 360000], origin), check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--event-cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root.parents[1]))
    cache = args.cache or root / ".raw"
    new = args.event_cache or cache
    tapes = read(HERE / "side_tapes.csv")
    by_date = defaultdict(list)
    for r in read(root / "gain_tapes.csv"):
        if r["file"].startswith("wtns/") and r["utc"] < "1977-03":
            by_date[r["utc"]].append((r, cache))
    table = []
    for stamp, group in by_date.items():
        table.append(measure("midnight", stamp, group)[0])
    folds = []
    for stamp in by_date:
        center = datetime.fromisoformat(stamp) - timedelta(days=1)
        if center.month % 2:
            t = center.isoformat()
            (row,) = [r for r in tapes if r["begin"] <= t < r["end"]]
            summary, folded = measure("previous_day", t, [(row, new)])
            table.append(summary)
            folds.append(folded)
    cycle = np.mean(folds, axis=0).T
    if not np.all(np.isfinite(cycle)):
        raise ValueError("Check phase coverage")
    save(
        HERE / "side_cycle.csv",
        ["phase", "ae5", *[f"temp{i}" for i in range(1, 7)]],
        ([round((i + 0.5) / 24, 6), *np.round(v, 6)] for i, v in enumerate(cycle)),
        args.check,
    )
    fields = [
        "window",
        "utc",
        "scans",
        "fewest_samples",
        "period_s",
        "ae5_amp",
        "ae5_iqr",
        "temp1",
        "temp2",
        "temp3",
        "temp4",
        "temp5",
        "temp6",
        "temp4_lag_s",
    ]
    save(HERE / "side.csv", fields, table, args.check)
    operations(tapes, new, args.check)


if __name__ == "__main__":
    main()
