# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Look for progressive bending-frequency changes during the core lifts."""

import argparse
import sys
from datetime import time

import numpy as np
from motion import HERE, table
from pause import SP_WORDS
from pulls_check import series
from shape import read

FREQ = np.arange(20, 201) / 10


def fit(t, y):
    # Project out the mean before solving the two normal equations at each frequency.
    theta = 2 * np.pi * FREQ[:, None] * (t - t[0])
    c, s = np.cos(theta), np.sin(theta)
    c -= c.mean(axis=1, keepdims=True)
    s -= s.mean(axis=1, keepdims=True)
    y = y - y.mean()
    cc, ss, cs, cy, sy = [(a * b).sum(axis=1) for a, b in [(c, c), (s, s), (c, s), (c, y), (s, y)]]
    power = (ss * cy**2 + cc * sy**2 - 2 * cs * cy * sy) / (cc * ss - cs**2) / (y @ y)
    return FREQ[power.argmax()], power.max(), np.average(FREQ, weights=power)


def trend(y):
    delta = y[:, None] - y[None, :]
    ranks = (delta > 0).sum(axis=1) + 0.5 * (delta == 0).sum(axis=1)
    return np.corrcoef(np.arange(len(y)), ranks)[0, 1]


def spectra(t, sp, events, trim):
    drop = ((sp == 0) | (sp == 1023)).any(axis=1) & bool(trim)
    times = (t[~drop, None] + (np.array(SP_WORDS) - 1) / 106).ravel()
    signal = sp[~drop].ravel()
    if not np.all(np.diff(times) > 0):
        raise ValueError("Check time order")
    for event in events:
        clock = time.fromisoformat(event["utc"])
        center = clock.hour * 3600 + clock.minute * 60 + clock.second
        shifts = range(-3, 4) if event["group"] == "count" else (0,)
        for shift in shifts:
            for width in (10, 5):
                a, b = np.searchsorted(times, [center + shift, center + shift + width])
                peak, power, mean = fit(times[a:b], signal[a:b])
                yield [
                    event["group"],
                    event["utc"],
                    int(trim),
                    width,
                    shift,
                    b - a,
                    peak,
                    round(power, 6),
                    round(mean, 6),
                ]


def replay(check):
    sys.path.insert(0, str(HERE.parents[1]))
    source = next(r for r in read("../ignitions.csv") if r["site"] == "15")
    events = read("axes.csv")
    t, sp, _ = series(source, stop=10 * 3600 + 11 * 60)
    detail, tests = [], []
    for trim in (1, 0):
        rows = list(spectra(t, sp, events, trim))
        detail.extend(rows)
        for width in (10, 5):
            for shift in range(-3, 4):
                group = np.array([r[6:] for r in rows if r[0] == "count" and r[3:5] == [width, shift]])
                for i, key in ((0, "peak"), (2, "mean")):
                    y = group[:, i]
                    tests.append(
                        [
                            trim,
                            width,
                            shift,
                            key,
                            *np.round([np.median(y[:5]), np.median(y[5:]), trend(y), trend(y[5:])], 5),
                        ]
                    )
    table(detail, "flex.csv", "group utc trim width shift n peak_hz fraction mean_hz", check)
    table(tests, "flex_trend.csv", "trim width shift metric first5 final7 rho12 rho7", check)
    ratios = []
    for group in ("count", "speech", "after"):
        a = np.array(
            [[float(r[k]) for k in ("sp", "x", "y", "z")] for r in events if r["group"] == group]
        )
        sp, x, y, z = a.T
        for key, d in [
            ("sp_lp", sp / np.linalg.norm(a[:, 1:], axis=1)),
            ("z_h", z / np.hypot(x, y)),
            ("y_x", y / x),
        ]:
            ratios.append(
                [
                    group,
                    key,
                    len(d),
                    round(np.median(d), 5),
                    round(trend(d), 5) if group == "count" else "",
                ]
            )
    table(ratios, "flex_ratios.csv", "group metric n median rho12", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
