"""Audit thermistor steps and two-cell dips in the first tape and later mornings."""

import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import pairwise

from commands import HADLEY, HERE, frames, pse, shadow

OUT = HERE / "traverse"
VISIT = datetime(1971, 8, 1, 17, 10, 43)
HOUR = timedelta(hours=1)
MINUTE = timedelta(minutes=1)


def samples(cycle, tapes):
    center = VISIT + timedelta(days=29.530588*cycle)
    start, end = center-12*HOUR, center+12*HOUR
    if not cycle:
        start, end = datetime(1971, 7, 31, 18, 52), datetime(1971, 8, 1, 18, 52)
    channels = defaultdict(list)
    for tape in tapes:
        for t, reason, _, frame, x, _ in frames(tape, start, end):
            if not reason and x <= 255:
                channels[frame].append((t, x))
    plate = sorted(channels[30])
    solar = {ch: sorted(channels[f]) for f, ch in pse.SOLAR.items()}
    for series in (plate, *solar.values()):
        if any(s >= t for (s, _), (t, _) in pairwise(series)):
            raise ValueError(f"Nonunique sample time on cycle {cycle}")
    return plate, solar


def replay():
    inputs = defaultdict(list)
    inputs[0] = [HADLEY]
    with (OUT / "mornings.csv").open() as fp:
        for row in csv.DictReader(fp):
            inputs[int(row["cycle"])].append(row)
    summary = []
    with (OUT / "thermistor.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["cycle", "utc", "AX2", "step", "two_step"])
        for cycle, tapes in sorted(inputs.items()):
            plate, solar = samples(cycle, tapes)
            steps, doubles = [], []
            previous = None
            out.writerow([cycle, plate[0][0].isoformat(timespec="milliseconds"), plate[0][1], "", ""])
            for (s, a), (t, b) in pairwise(plate):
                delta = b-a if 53 <= (t-s).total_seconds() <= 56 else None
                double = previous+delta if previous is not None and delta is not None else None
                if delta is not None:
                    steps.append(delta)
                if double is not None:
                    doubles.append(double)
                out.writerow([cycle, t.isoformat(timespec="milliseconds"), b, delta, double])
                previous = delta
            t = plate[0][0].replace(second=0, microsecond=0) + 6*MINUTE
            counts = Counter()
            while t+timedelta(seconds=456) <= plate[-1][0]:
                counts[shadow(solar, t)] += 1
                t += MINUTE
            summary.append([cycle, len(plate), sum(x >= 254 or x <= 1 for _, x in plate),
                            len(steps), sum(d > 1 for d in steps), sum(d < -1 for d in steps),
                            sum(d >= 4 for d in steps), max(steps), len(doubles),
                            sum(d >= 10 for d in doubles), max(doubles),
                            counts[True], counts[False], counts[None]])
    with (OUT / "cycles.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["cycle", "samples", "rail", "pairs", "up_gt1", "down_gt1", "up_ge4", "max_up",
                      "triples", "up_ge10", "max_two", "matches", "misses", "unavailable"])
        out.writerows(summary)


if __name__ == "__main__":
    replay()
