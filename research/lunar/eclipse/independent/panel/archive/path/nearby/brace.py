# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare leg bracing and downward pushes to the two solo efforts."""

import argparse
from itertools import product

import numpy as np
from match import changes, compatible
from motion import HERE, LP_WORDS, TAPE_WORDS, frames, stamp, table
from pause import SP_WORDS, scan
from pulls_check import series
from shape import read
from solo import LIFTS, ZERO

PUSH = 17 * 3600 + 34 * 60
PHOTO = 9 * 3600 + 56 * 60 + 20
FIRST = {
    "adjacent": PUSH + 21 * 60 + 16,
    "trench": PUSH + 22 * 60 + 20,
    "track": PUSH + 23 * 60 + 36,
    "beside_track": PUSH + 24 * 60 + 16,
    "plate": PUSH + 26 * 60 + 38,
    "wall": PUSH + 27 * 60 + 48,
    "collapse": PUSH + 28 * 60 + 14,
    "pull_1": ZERO + LIFTS[0],
    "pull_2": ZERO + LIFTS[1],
}
SECOND = {"toes": PHOTO + 96, "pivot": PHOTO + 106}


def traces():
    t, fields, _, ok = frames(HERE.parents[1], unpack=True)
    use = ok & (t >= PUSH + 20 * 60)
    sp = fields[use][:, [TAPE_WORDS.index(i) for i in SP_WORDS]]
    lp = fields[use][:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    source = next(r for r in read("../ignitions.csv") if r["site"] == "15")
    return (t[use], sp, lp), series(source)


def levels(t, sp, lp):
    rms, rail = changes(sp, lp)
    rms[rail] = np.nan
    return t, rms


def measure(t, x, events, width, offset):
    starts = np.array(list(events.values())) - width / 2 + offset
    channels = [scan(t, v, starts, width, 0.8) for v in x.T]
    scores = np.column_stack([s for s, _ in channels])
    return starts, scores, channels[0][1]


def replay(check):
    days = [levels(*x) for x in traces()]
    result = []
    pulls = [list(FIRST).index(k) for k in ("pull_1", "pull_2")]
    for width, offset in product((10, 5), range(-3, 4)):
        first = measure(*days[0], FIRST, width, offset)
        second = measure(*days[1], SECOND, width, offset)
        targets = first[1][pulls]
        for day, events, data in ((1, FIRST, first), (2, SECOND, second)):
            t, x = days[day - 1]
            starts, scores, counts = data
            matches = [compatible(p, scores, 1.25) for p in targets]
            for i, (name, center) in enumerate(events.items()):
                row = [day, name, stamp(center), width, offset, int(counts[i])]
                if not np.isfinite(scores[i]).all():
                    result.append([*row, *([""] * 7)])
                    continue
                lo, hi = np.searchsorted(t, [starts[i], starts[i] + width])
                peak = round(np.nanmax(x[lo:hi, 0]), 5)
                result.append(
                    [*row, *np.round(scores[i], 5), peak, int(matches[0][i]), int(matches[1][i])]
                )
    table(
        result, "brace.csv", "august scene utc width shift frames sp x y z peak match_1 match_2", check
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
