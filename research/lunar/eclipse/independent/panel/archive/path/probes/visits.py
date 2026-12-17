"""Look for persistent dips across each station's full housekeeping scan."""

import csv
import itertools
import sys
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

from commands import HADLEY, VISIT, frames

WINDOWS = (
    (VISIT, "1971-02-06T11:59:51", "12:03:30"),
    (HADLEY, "1971-08-01T17:10:30", "17:12:30"),
    (HADLEY, "1971-08-01T17:28:30", "17:30:30"),
)
MARGIN = timedelta(minutes=5)


def screen(samples, start, end):
    before = [x for t, x in samples if t < start]
    during = [(t, x) for t, x in samples if start <= t < end]
    after = [x for t, x in samples if t >= end]
    levels = [median(group) if group else "" for group in (before, after)]
    counts = [len(before), len(during), len(after)]
    values = " ".join(str(x) for t, x in during)
    if min(len(before), len(after)) < 3 or len(during) < 2:
        return [*counts, *levels, values, "", ""]
    pairs = [
        max(x, y) for (a, x), (b, y) in itertools.pairwise(during) if 53 <= (b - a).total_seconds() <= 56
    ]
    low = sum(x <= min(levels) - 2 for t, x in during)
    return [*counts, *levels, values, low, int(min(pairs) <= min(levels) - 2) if pairs else ""]


def visit(source, stamp, stop, scans, readings):
    start = datetime.fromisoformat(stamp)
    end = datetime.fromisoformat(stamp[:11] + stop)
    traces = [[] for _ in range(90)]
    for t, reason, _, frame, value, receiver in frames(source, start - MARGIN, end + MARGIN):
        if not reason and value > 255:
            reason = "invalid_hk"
        if frame in (21, 24, 25, 26, 27, 28, 29, 30, 40, 41, 42, 56, 83, 84) or reason:
            readings.writerow(
                [stamp, t.isoformat(timespec="milliseconds"), receiver, frame, value, reason or ""]
            )
        if not reason and frame < 90:
            traces[frame].append((t, value))
    diff = [
        (t, x - y) for t, x in traces[27] for u, y in traces[42] if 9.0 <= (u - t).total_seconds() <= 9.1
    ]
    for slot, samples in [*enumerate(traces), ("27-42", diff)]:
        row = screen(sorted(samples), start, end)
        scans.writerow([stamp, slot, *row])
        if slot in (27, 42, "27-42") or row[-1]:
            print(stamp, slot, *row)


def main():
    with (HERE / "scans.csv").open("w") as a, (HERE / "readings.csv").open("w") as b:
        scans = csv.writer(a, lineterminator="\n")
        readings = csv.writer(b, lineterminator="\n")
        scans.writerow(
            [
                "visit",
                "slot",
                "pre",
                "inside",
                "post",
                "pre_median",
                "post_median",
                "values",
                "low",
                "persistent",
            ]
        )
        readings.writerow(["visit", "utc", "receiver", "slot", "count", "rejection"])
        for window in WINDOWS:
            visit(*window, scans, readings)


if __name__ == "__main__":
    main()
