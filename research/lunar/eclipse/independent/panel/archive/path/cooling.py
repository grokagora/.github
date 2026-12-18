"""Check the eclipse-derived model against the later recovery and the return visit."""

import argparse
import csv
from datetime import datetime
from math import exp, inf, log, sqrt

from continuity import HADLEY, frames, save
from field import HERE


def trace():
    for t, reason, _, slot, val, _ in frames(
        HADLEY, datetime(1971, 8, 1, 16, 54), datetime(1971, 8, 1, 17, 45)
    ):
        if not reason and slot in (30, 26, 41, 84) and val <= 255:
            yield t, slot, val


def replay(check):
    readings = list(trace())
    plate = [(t, x) for t, slot, x in readings if slot == 30]
    first = next(i for i, (_, x) in enumerate(plate) if x == 254)
    second = next(i for i, (t, x) in enumerate(plate) if t.minute == 28 and x == 248)
    t0 = plate[first][0]
    t1 = plate[second][0]
    # Hold the baseline at the last pre-visit level. The first step set the
    # timescale, so only score the remaining intervals before the second visit.
    base = plate[first - 2][1]
    high = plate[first][1] - base
    tau = (plate[first + 1][0] - t0).total_seconds() / log(high / (plate[first + 1][1] - base))
    tail = []
    for t, y in plate[first + 2 : second]:
        expected = base + high * exp(-(t - t0).total_seconds() / tau)
        tail.append(
            [t.isoformat(timespec="milliseconds"), y, round(expected, 4), round(y - expected, 4)]
        )
    save("cooling", "utc measured predicted residual", tail, check)
    print("Recovery RMS", sqrt(sum(row[3] ** 2 for row in tail) / len(tail)))
    with (HERE / "shade.csv").open() as fp:
        gains = [float(r["gain"]) for r in csv.DictReader(fp)]
    intervals = []
    bright = [t for t, slot, x in readings if slot != 30 and x > 30 and plate[second - 1][0] < t < t1]
    assert len(bright) == 3
    for start, end in zip([plate[second - 1][0], *bright], [*bright, t1]):
        gap = (end - start).total_seconds()
        wait = (t1 - end).total_seconds()
        for scale in [inf, 1000, tau, 120]:
            for gain in [min(gains), max(gains)]:
                maximum = (
                    gain * gap
                    if scale == inf
                    else gain * scale * (1 - exp(-gap / scale)) * exp(-wait / scale)
                )
                durations = []
                for rise in (3, 4):
                    length = (
                        rise / gain
                        if scale == inf
                        else -scale * log(1 - rise * exp(wait / scale) / (scale * gain))
                    )
                    durations.append(round(length, 3))
                intervals.append(
                    [
                        start.time().isoformat(timespec="milliseconds"),
                        end.time().isoformat(timespec="milliseconds"),
                        gap,
                        round(scale, 3),
                        gain,
                        round(maximum, 4),
                        *durations,
                    ]
                )
    save("blind", "start end gap_s decay_s rate max_counts three_s four_s", intervals, check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
