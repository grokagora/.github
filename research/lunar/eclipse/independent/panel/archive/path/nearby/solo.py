"""Test the two earlier pulls on the August 1 telemetry at fixed journal times."""

import argparse

import numpy as np
from motion import HERE, LP_WORDS, TAPE_WORDS, frames, stamp, table
from pause import SP_WORDS, scan

# Journal 148:29:26–148:30:56. Times are seconds after 18:03 UTC.
ZERO = 18 * 3600 + 180
CALLS = np.array([26, 37, 39, 46, 49, 56, 65, 67, 91, 101, 105, 116])
LIFTS = np.array([49, 67])
GRID = np.arange(26, 117)


def measurements():
    t, fields, _, ok = frames(HERE.parents[1], unpack=True)
    use = ok & (t >= ZERO) & (t < ZERO + 150)
    sp = fields[use][:, [TAPE_WORDS.index(i) for i in SP_WORDS]]
    lp = fields[use][:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    ds = np.diff(sp, axis=1)[:, np.diff(SP_WORDS) == 2]
    dl = np.diff(lp, axis=1).reshape(len(lp), -1)
    for name, data, delta in [("SP", sp, ds), ("LP", lp.reshape(len(lp), -1), dl)]:
        rail = ((data == 0) | (data == 1023)).any(axis=1)
        rms = np.sqrt(np.mean(delta**2, axis=1))
        yield name, t[use] - ZERO, rms, rail


def compare(series):
    a, b = LIFTS - GRID[0]
    other = series[np.setdiff1d(CALLS, LIFTS) - GRID[0]]
    threshold = np.median(other)
    low = min(series[a], series[b])
    length = b - a
    pairs = np.minimum(series[:-length], series[length:])
    return [
        *np.round([series[a], series[b], threshold], 4),
        int(low > threshold),
        int((pairs >= low).sum()),
        len(pairs),
        int((series >= low).sum()),
        len(series),
    ]


def replay(check):
    detail, results = [], []
    for metric, t, rms, rails in measurements():
        for trim in (False, True):
            x = np.where(rails & trim, np.nan, rms)
            for width, lead in [(10, 5), (5, 2.5), (10, 0)]:
                for shift in range(-3, 4):
                    times = GRID - lead + shift
                    scores, n = scan(t, x, times, width, 0.8)
                    if not np.all(np.isfinite(scores)):
                        raise ValueError(f"Check coverage {metric}, {width}, {shift}")
                    results.append([metric, int(trim), width, lead, shift, *compare(scores)])
                    if (trim, width, lead, shift) == (False, 10, 5, 0):
                        for second, value, count in zip(GRID, scores, n, strict=True):
                            role = "lift" if second in LIFTS else "other" if second in CALLS else ""
                            detail.append([metric, stamp(ZERO + second), role, round(value, 4), count])
    table(detail, "solo.csv", "metric center_utc label score frames", check)
    table(
        results,
        "solo_scores.csv",
        "metric trim seconds lead shift first second median_other both_higher pair_ge pairs grid_ge grid",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
