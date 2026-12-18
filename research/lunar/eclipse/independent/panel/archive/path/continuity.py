"""Cross-check magnetic gaps and range changes against the Apollo 15 seismic tapes."""

import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from datetime import datetime, timedelta
from itertools import pairwise
from math import dist
from pathlib import Path

from field import DAY, HERE, STEP_US, utc, vectors

sys.path.insert(0, str(HERE.parent))
from commands import HADLEY, frames

STEP = STEP_US / 1e6


def record():
    with (HERE / "ignitions.csv").open() as fp:
        second = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    for tape in (HADLEY, second):
        for t, reason, code, slot, value, receiver in frames(
            tape, DAY - timedelta(days=1), DAY + timedelta(days=1)
        ):
            if not reason and value <= 255 and slot < 90:
                yield (t - DAY).total_seconds(), code, slot, value, receiver


def commands(rows):
    for t, code, slot, _, receiver in rows:
        if code in (0o42, 0o43, 0o123, 0o124, 0o125, 0o127, 0o131, 0o132, 0o133, 0o134):
            yield [utc(t), f"{code:03o}", slot, receiver]


def gaps(valid, rows):
    times = [r[0] for r in rows]
    if any(a >= b for a, b in pairwise(times)):
        raise ValueError("Check tape overlaps")
    for (a, u), (b, v) in pairwise(valid):
        if b - a <= 0.5:
            continue
        missing = round((b - a) / STEP) - 1
        segment = rows[bisect_right(times, a + 0.02) : bisect_left(times, b - 0.02)]
        jumps = sum((y[2] - x[2]) % 90 != 1 for x, y in pairwise(segment))
        ids = " ".join(str(i) for i in sorted({s[4] for s in segment}))
        yield [utc(a), utc(b), round(b - a, 6), missing, len(segment), jumps, ids, *u, *v]


def scales(valid, commands):
    times = [s for s, _ in valid]
    switches = [s for s, c, *_ in commands if c == 0o123 and 0 <= s < 86400]
    for a, b in pairwise([0, *switches, 86400]):
        # Trim both ends to keep the gain transition out of the reference periods.
        block = valid[bisect_left(times, a + 5) : bisect_left(times, b - 5)]
        if len(block) < 50:
            continue
        sizes = [dist(x, y) for (t, x), (s, y) in pairwise(block) if s - t < 0.32 and x != y]
        sizes.sort()
        yield [
            utc(a),
            utc(b),
            len(sizes),
            round(sizes[len(sizes) // 10], 5),
            sum(0.15 < x < 0.24 for x in sizes),
            sum(0.34 < x < 0.44 for x in sizes),
        ]


def report(args):
    rows = list(record())
    valid = [r for r in vectors(args.cache) if r[1] is not None]
    holes = list(gaps(valid, rows))
    longest = max(holes, key=lambda r: r[2])
    lo, hi = [(datetime.fromisoformat(longest[k]) - DAY).total_seconds() for k in (0, 1)]
    detail = [
        [utc(t), slot, count, station, format(code, "03o") if code is not None else ""]
        for t, code, slot, count, station in rows
        if lo + 0.02 < t < hi - 0.02
    ]
    tables = [
        (
            "interruptions",
            "last_valid next_valid separation_s missing good_frames slot_breaks receivers x_before y_before z_before x_after y_after z_after",
            holes,
        ),
        ("continued", "utc slot housekeeping receiver accepted_octal", detail),
        ("ranges", "utc accepted_octal slot receiver", list(commands(rows))),
        (
            "scale",
            "start_utc end_utc nonzero_steps p10_nt fine_steps coarse_steps",
            list(scales(valid, rows)),
        ),
    ]
    for file, header, items in tables:
        save(file, header, items, args.check)


def save(file, header, items, check):
    path = HERE / (file + ".csv")
    if check:
        with path.open() as fp:
            expected = list(csv.reader(fp))
        if expected != [header.split(), *[list(map(str, r)) for r in items]]:
            raise ValueError(f"{path.name} differs")
    else:
        with path.open("w") as fp:
            out = csv.writer(fp, lineterminator="\n")
            out.writerow(header.split())
            out.writerows(items)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--cache", type=Path, default=HERE / ".raw")
    report(p.parse_args())
