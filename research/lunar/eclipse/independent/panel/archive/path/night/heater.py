"""Reconstruct the September 1974 Apollo 15 thermal shutdown and check all 76 midnights."""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import HERE, by_receiver, frames, nights, pooled, read, save

START = datetime(1974, 9, 11)
HOUR = 3600000
DAY = HOUR * 24


def auto_modes(b):
    counts = b[:, 3]
    on = (counts >= 0) & (counts <= 0o25)
    off = (counts >= 0o37) & (counts <= 0o110)
    return [int(on.sum()), int(off.sum()), int((~(on | off)).sum())]


def summary(b):
    clean = b[b[:, 2] <= 8]
    rms = round(np.median(clean[:, 1]), 9) if len(clean) else ""
    return [len(b), *auto_modes(b), np.median(b[:, 4]), len(clean), rms]


def annual(rows):
    t = [(datetime.fromisoformat(r[0]) - datetime(1972, 2, 1)).total_seconds() for r in rows]
    x = np.cos(2 * np.pi * np.array(t) / (86400 * 365.2422))
    temp = np.array([r[6] for r in rows])
    for name, i in [("xa", 1), ("tape", 8)]:
        y = np.log([r[i] for r in rows])
        for subset, keep in [
            ("all", temp >= 0),
            ("auto_on", np.array([r[2] == r[3] for r in rows])),
            ("omit_0_303", ~np.isin(temp, [0, 303])),
        ]:
            z = np.column_stack((x, y))[keep]
            a = np.column_stack((np.ones(keep.sum()), temp[keep]))
            residual = z - a @ np.linalg.lstsq(a, z, rcond=None)[0]
            r = [round(np.corrcoef(data.T)[0, 1], 6) for data in (z, residual)]
            yield [name, subset, len(z), *r]


def incident(cache):
    import shield_raw

    if cache:
        shield_raw.CACHE = cache
    scans = []
    for src in read(HERE / "heater_tapes.csv"):
        shield_raw.fetch(src)
        src["utc"] = src["begin"][:10] + "T00:00:00"
        data = frames(shield_raw.CACHE, src, DAY)
        b = pooled(by_receiver(data[data[:, 0] >= 0]))
        b[:, [0, 5]] += (datetime.fromisoformat(src["utc"]) - START).total_seconds() * 1000
        scans.append(b)
    return np.vstack(scans)


def stamp(ms):
    return (START + timedelta(milliseconds=float(ms))).isoformat(timespec="milliseconds")


def landmarks(b):
    off = np.flatnonzero((b[:, 3] >= 0o37) & (b[:, 3] <= 0o110))
    zeros = np.flatnonzero(b[:, 4] == 0)
    if np.any(np.diff(zeros) != 1):
        raise ValueError("Non-contiguous zero medians")
    recovery = zeros[-1] + 1
    marks = [
        ("prior", off[0] - 1),
        ("first_off", off[0]),
        ("first_zero", zeros[0]),
        ("last_off", off[-1]),
        ("intermediate", off[-1] + 1),
        ("auto_on", off[-1] + 2),
        ("last_zero", zeros[-1]),
        ("first_positive", recovery),
        ("first_500", recovery + np.flatnonzero(b[recovery:, 4] >= 500)[0]),
    ]
    for label, i in marks:
        row = b[i]
        yield [label, stamp(row[5]), int(row[3]), int(row[4]), int(row[2])]
    print(f"{len(zeros)} zero medians in {len(b)} scans")


def contrasts(b, root):
    from receipts import commands

    times = sorted(
        t
        for t, code, good, _ in commands(root / ".raw")
        if good and code == 12 and START <= t < START + timedelta(days=11)
    )
    if len(times) != 4:
        raise ValueError("Check command history")
    clean = b[b[:, 2] <= 8]
    for label, a, z in [("off", times[0], times[0]), ("restore", times[1], times[-1])]:
        first, last = [(t - START).total_seconds() * 1000 for t in (a, z)]
        t = clean[:, 5]
        for hours in (1, 3, 6, 12, 24):
            before = clean[(t >= first - HOUR * hours) & (t < first - 60000)]
            after = clean[(t >= last + 60000) & (t < last + HOUR * hours)]
            x, y = np.median(before[:, 1]), np.median(after[:, 1])
            yield [
                label,
                stamp(first),
                stamp(last),
                hours,
                len(before),
                len(after),
                np.median(before[:, 4]),
                np.median(after[:, 4]),
                round(x, 9),
                round(y, 9),
                round(100 * (y / x - 1), 4),
            ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path, help="directory with the 76 nights of tapes")
    parser.add_argument("--event-cache", type=Path, help="alternate directory for the 11 daily tapes")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.extend([str(root), str(root.parents[3])])
    rows = [[utc, xa, *summary(pooled(groups))] for utc, xa, groups in nights(root, args.cache)]
    fields = ["scans", "auto_on", "auto_off", "other", "dl07", "clean_n", "clean_rms"]
    save("heater.csv", ["utc", "xa", *fields], rows, args.check)
    save("heater_scores.csv", ["series", "subset", "n", "r", "partial_r"], annual(rows), args.check)
    b = incident(args.event_cache or args.cache)
    hourly = []
    for start in range(0, 11 * DAY, HOUR):
        part = b[(b[:, 5] >= start) & (b[:, 5] < start + HOUR)]
        if len(part):
            hourly.append([stamp(start), *summary(part)])
    save("heater_hours.csv", ["utc", *fields], hourly, args.check)
    save(
        "heater_times.csv",
        ["milestone", "al6_utc", "al6", "dl07", "peak_jump"],
        landmarks(b),
        args.check,
    )
    save(
        "heater_edges.csv",
        [
            "edge",
            "first_cmd",
            "last_cmd",
            "hours",
            "before_n",
            "after_n",
            "before_dl07",
            "after_dl07",
            "before_rms",
            "after_rms",
            "change_pct",
        ],
        contrasts(b, root),
        args.check,
    )


if __name__ == "__main__":
    main()
