# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Give later forceful work every full window in each of four intervals."""

import argparse
import sys
from itertools import product

import numpy as np
from match import changes, compatible
from motion import HERE, stamp, table
from pause import scan
from pulls_check import series
from shape import read
from voice import utc

INTERVALS = {
    "vise": ("2646", "2656"),
    "turn": ("2904", "3026"),
    "treadle": ("3125", "3259"),
    "all": ("1807", "3642"),
}


def comparisons(calls, targets, controls, starts, trim, width):
    for call, target in zip(calls, targets, strict=True):
        select = compatible(target, controls, 1.25)
        y = controls[select, 0]
        record = [trim, width, stamp(call), round(target[0], 5), len(y)]
        if not len(y):
            yield [*record, "", "", ""]
            continue
        yield [*record, round(np.median(y), 5), round(y.max(), 5), stamp(starts[select][y.argmax()])]


def replay(check):
    sys.path.insert(0, str(HERE.parents[1]))
    source = next(r for r in read("../ignitions.csv") if r["site"] == "15")
    calls = np.array(
        [utc(r["get"][4:].replace(":", "")) for r in read("voice.csv") if r["counting"] == "1"]
    )
    t, sp, lp = series(source, utc("3642") + 3)
    values, rail = changes(sp, lp)
    maxima, matched = [], []
    grid = np.arange(utc("0936"), utc("3642") + 4)
    for trim, width in product((0, 1), (10, 5)):
        x = np.where(rail[:, None], np.nan, values) if trim else values
        scores = np.column_stack([scan(t, y, grid, width, 0.8)[0] for y in x.T])
        targets = scores[calls - grid[0]]
        for (activity, (a, b)), pad in product(INTERVALS.items(), (0, 3)):
            starts = np.arange(utc(a) - pad, utc(b) + pad - width + 1)
            eligible = scores[starts - grid[0]]
            valid = np.isfinite(eligible).all(axis=1)
            controls = eligible[valid]
            pos = controls[:, 0].argmax()
            peak = controls[pos, 0]
            maxima.append(
                [
                    activity,
                    trim,
                    width,
                    pad,
                    stamp(starts[valid][pos]),
                    len(starts),
                    len(controls),
                    round(peak, 5),
                    round(np.median(targets[:, 0]), 5),
                    int((targets[:, 0] > peak).sum()),
                ]
            )
            if activity != "all" or pad:
                continue
            matched.extend(comparisons(calls, targets, controls, starts[valid], trim, width))
    table(
        maxima,
        "free.csv",
        "activity trim width pad strongest total valid max_sp count_median above",
        check,
    )
    table(matched, "free_matches.csv", "trim width call_utc score n median_sp max_sp strongest", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
