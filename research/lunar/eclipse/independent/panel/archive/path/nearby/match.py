# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Match extraction windows on three long-period axes before comparing short-period strength."""

import argparse
import sys

import numpy as np
from motion import HERE, stamp, table
from pause import SP_WORDS, scan
from pulls_check import series
from shape import read
from voice import utc


def sample(starts, stop):
    sys.path.insert(0, str(HERE.parents[1]))
    source = next(r for r in read("../ignitions.csv") if r["site"] == "15")
    return scores(starts, *series(source, stop))


def changes(sp, lp):
    x = np.column_stack([sp, lp.reshape(len(lp), -1)])
    rail = ((x == 0) | (x == 1023)).any(axis=1)
    ds = np.diff(sp.astype(float), axis=1)[:, np.diff(SP_WORDS) == 2]
    dl = np.diff(lp.astype(float), axis=1)
    values = np.sqrt(np.column_stack([(ds**2).mean(axis=1), (dl**2).mean(axis=1)]))
    return values, rail


def scores(starts, t, sp, lp):
    values, rail = changes(sp, lp)
    values[rail] = np.nan
    return np.array([scan(t, channel, starts, 10, 0.8)[0] for channel in values.T]).T


def compatible(target, controls, factor):
    fold = controls[:, 1:] / target[1:]
    return ((fold >= 1 / factor) & (fold <= factor)).all(axis=1)


def replay(check):
    calls = read("voice.csv")
    times = np.array([utc(r["get"][4:].replace(":", "")) for r in calls])
    counted = times[[int(r["counting"]) == 1 for r in calls]]
    ordinary = times[(abs(times[:, None] - counted) >= 10).all(axis=1)]
    stop = utc("3642")
    after = np.arange(utc("1757") + 10, stop - 9, 10)
    starts = np.concatenate([counted, ordinary, after])
    values = sample(starts, stop)
    k, m = len(counted), len(counted) + len(ordinary)
    windows, pairs = [], []
    for i, (start, row) in enumerate(zip(starts, values)):
        label = "count" if i < k else "speech" if i < m else "after"
        windows.append([label, stamp(start), *[round(v, 5) if np.isfinite(v) else "" for v in row]])
    for pool, controls in [("after", slice(m, None)), ("speech", slice(k, m))]:
        comp = values[controls]
        for factor in (1.25, 1.15, 1.5):
            for start, target in zip(counted, values[:k]):
                use = compatible(target, comp, factor)
                row = [pool, factor, stamp(start), int(use.sum())]
                if not use.any():
                    pairs.append([*row, "", "", ""])
                    continue
                typical = np.median(comp[use, 0])
                ids = " ".join(stamp(s) for s in starts[controls][use])
                pairs.append([*row, round(typical, 5), round(target[0] / typical, 5), ids])
    table(windows, "axes.csv", "group utc sp x y z", check)
    table(pairs, "match.csv", "pool factor utc n median_sp ratio controls", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
