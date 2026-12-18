"""Test whether the 3–8 Hz increase scales with the high-frequency background."""

import argparse
import csv

import numpy as np
from spectrum import AWAY, BAND, HERE, HZ, INTERVALS, LINE, night, save, slope


def replay(check):
    with (HERE / "midnights.csv").open() as fp:
        results = [night(HERE, r) for r in csv.DictReader(fp)]
    dates, stats, values = zip(*results, strict=True)
    x = np.array(stats)[:, 0]
    power = np.array(values)
    names = ("early", "development", "later", "pooled")
    by_date, comparisons = [], []
    for label, mask in [("all", HZ >= 0), ("off_lines", ~LINE), ("wide_cut", AWAY)]:
        mid = mask & BAND
        high = mask & (HZ >= 10)
        a, b = power[:, mid].sum(1), power[:, high].sum(1)
        if min(a.min(), b.min()) <= 0:
            raise ValueError("Nonpositive band power")
        for dt, f, u, v in zip(dates, x, a, b, strict=True):
            by_date.append([label, dt.isoformat(), f, u, v, u / v])
        ref = np.median(power, axis=0)
        for group, k in zip(names, INTERVALS, strict=True):
            m = 200 * slope(x[k], a[k]) / ref[mid].sum()
            h = 200 * slope(x[k], b[k]) / ref[high].sum()
            fits = [100 * np.expm1(2 * slope(x[k], np.log(z[k]))) for z in (a, b, a / b)]
            comparisons.append([label, group, len(x[k]), m, h, *fits])
    save("power_dates.csv", "screen utc feb_cos mid high ratio", by_date, check)
    save(
        "power_ratio.csv",
        "screen interval n mid_scaled high_scaled mid_pct high_pct ratio_pct",
        comparisons,
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
