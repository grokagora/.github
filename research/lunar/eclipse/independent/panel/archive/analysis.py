# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the predicted effects on earlier PSE and later work tape records."""

import csv
import gzip
from collections import defaultdict
from datetime import datetime

import numpy as np
from scipy.ndimage import median_filter

from levels import ZERO, report, scale
from readings import BASE, HERE, PANEL

LUNAR = BASE.parent


def sec(day, stamp):
    return (datetime.fromisoformat(stamp.rstrip("Z")) - datetime.fromisoformat(day)).total_seconds()


def signals():
    samples = defaultdict(lambda: defaultdict(list))
    for src in [BASE / "optical-raw.csv.gz", BASE / "shield-raw.csv.gz", PANEL / "partial.csv.gz",
                HERE / "temperatures.csv.gz", HERE / "work.csv.gz"]:
        with gzip.open(src, "rt") as fp:
            for r in csv.DictReader(fp):
                key = r["date"], r["site"]
                if r["site"] in ("14", "15") and r["channel"].startswith("AX"):
                    samples[key][r["channel"]].append((sec(key[0], r["utc"]), int(r["count"])))
    return {key: {c: np.asarray(sorted(v)).T for c, v in data.items()} for key, data in samples.items()}


def interpolate(series, query):
    t, y = series
    val = np.interp(query, t, y, left=np.nan, right=np.nan)
    right = np.clip(np.searchsorted(t, query), 1, len(t)-1)
    val[(t[right] - t[right-1] > 120) & (query < t[right])] = np.nan
    return val


def ratio(data, channel):
    t, x = data[channel]
    y = interpolate(data["AX6"], t)
    day = scale(data["AX6"][1])[0]
    keep = y > day * 0.2
    return t[keep], x[keep]/scale(x)[0] * day/y[keep]


def window(t, x, a, b):
    selected = x[(t >= a) & (t < b) & np.isfinite(x)]
    return float(np.median(selected)) if len(selected) >= 0.75*(b-a)/54.34 else np.nan


def timing(t, x, moon):
    y = median_filter(x, size=9)
    day = scale(x)[0]
    depth = 1 - y.min()/day
    middle = np.median(t[y <= y.min() + .1*(y.max()-y.min())])
    coverage = np.sum(abs(t-moon) < 10800)*54.34/21600
    return round(depth*100, 2), round(min(1., coverage), 3), round(middle, 2)


def temperature(data, ref):
    t, values = data["AX2"]
    clipped = (values <= 1) | (values >= 254)
    # A saturated or wrapped code cannot be mapped to a plate temperature.
    inside = (t >= ref) & (t < ref+3600)
    fraction = np.mean(clipped[inside]) if inside.any() else np.nan
    ti, ri = ratio(data, "AX4")
    valid = inside & ~clipped
    x = interpolate((ti, ri), t[valid])
    good = np.isfinite(x)
    y = -values[valid][good]
    corr = np.corrcoef(x[good], y)[0, 1] if good.sum() >= 10 and np.ptp(y) else np.nan
    _, wall = data["AX1"]
    return round(fraction, 3), int(good.sum()), round(corr, 4), round(float(scale(wall)[0]-np.min(median_filter(wall, 9))), 1)


def run():
    with (LUNAR / "moons.csv").open() as fp:
        moons = {r["full_moon_ut"][:10]: r["full_moon_ut"] for r in csv.DictReader(fp)}
    with (LUNAR / "geometry/contacts.csv").open() as fp:
        table = {(r["date"], r["station"][1:]): r for r in csv.DictReader(fp)}
    shifts = [["date", "site", "cell", "deep", *[f"diff_{i}_pp" for i in range(20, 81, 10)], "n",
               "shift_s", "reversals_half", "reversals_one", "parities", "phase_min_s", "phase_max_s",
               "rms_zero", "rms_33", "rms_150"]]
    peaks = [["date", "site", "depth_pct", "coverage", "center_s", "expected_s", "offset_s"]]
    checks = [["date", "site", "AX2_rail_fraction", "AX2_valid", "AX2_ratio_r", "AX1_drop",
               "AX4_before", "AX4_after", "AX4_late", "AX5_before", "AX5_after", "AX5_late"]]
    for key, data in sorted(signals().items()):
        if key not in table:
            continue
        d, site = key
        entry = table[key]
        first, last, peak = [sec(d, entry[k+"_utc"]) for k in ("first", "last", "peak")]
        origin = sec(d, moons[d])
        depth, coverage, center = timing(*data["AX6"], origin)
        peaks.append([d, site, depth, coverage, center, peak, round(center-peak, 2)])
        exit_time = sec(d, entry["full_out_utc"]) if entry["full_out_utc"] else peak
        current = [d, site, *temperature(data, exit_time)]
        for ch in ("AX4", "AX5"):
            row, errors = report(key, ch, data["AX6"], data[ch])
            rms = [""]*3 if errors is None else [round(np.sqrt(errors[ZERO+i]), 3) for i in (0, 33, 150)]
            shifts.append([*row, *rms])
            t, r = ratio(data, ch)
            for a, b in [(first-1800, first-600), (last+600, last+1800), (last+3600, last+5400)]:
                current.append(round(window(t, r, a, b), 4))
        checks.append(current)
    for name, rows in (("levels", shifts), ("peaks", peaks), ("response", checks)):
        with (HERE / f"{name}.csv").open("w") as fp:
            csv.writer(fp, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    run()
