"""Count rapid thermistor changes on the deployment tape and later mornings."""

import csv
from bisect import bisect_left, bisect_right
from datetime import datetime, timedelta

from daylight import HERE, frames, save, stamp

PAD = timedelta(seconds=5)


def regular(left, right):
    return 53 <= (right[0] - left[0]).total_seconds() <= 56


def compare(src, year):
    points, flags = [], []
    for t, reason, _, frame, value, _ in frames(src, datetime(year, 1, 1), datetime(year + 1, 1, 1)):
        if reason:
            flags.append(t)
        elif frame == 30 and value <= 255:
            points.append((t, value))
    points.sort()
    flags.sort()
    scores, examples = [], []
    for band in (False, True):
        pairs = triples = small = large = double = pulse = 0
        for i, (t, value) in enumerate(points[:-1]):
            if band and not 240 <= value <= 253:
                continue
            if not regular(points[i], points[i + 1]):
                continue
            pairs += 1
            u, next_value = points[i + 1]
            step = next_value - value
            small += step > 1
            large += step >= 4
            if i + 2 < len(points) and regular(points[i + 1], points[i + 2]):
                triples += 1
                last = points[i + 2][1]
                double += last - value >= 10
                pulse += step >= 4 and last - next_value <= -2
            else:
                last = None
            if not band and (step > 1 or (last is not None and last - value >= 10)):
                flagged = bisect_right(flags, u + PAD) - bisect_left(flags, u - PAD)
                examples.append([src["file"], stamp(u), value, next_value, last, flagged])
        scores.append(
            [
                src["file"],
                "240-253" if band else "all",
                len(points),
                pairs,
                small,
                large,
                triples,
                double,
                pulse,
            ]
        )
    return scores, examples


if __name__ == "__main__":
    with (HERE.parent / "stations.csv").open() as fp:
        first = next(r for r in csv.DictReader(fp) if r["file"] == "p15s/pse.a15.1.1")
    with (HERE / "fresh.csv").open() as fp:
        sources = [first] + [r for r in csv.DictReader(fp) if r["site"] == "15"]
    results, examples = [], []
    for row in sources:
        totals, jumps = compare(row, int(row.get("begin", "1971")[:4]))
        results.extend(totals)
        examples.extend(jumps)
    save("plate", "file start_band readings pairs gt1 ge4 triples ge10 pulse", results)
    save("jumps", "file utc_at_middle previous middle following flagged_within_5s", examples)
