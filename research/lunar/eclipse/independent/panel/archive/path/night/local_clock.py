"""Recenter the three-station February comparison at each site's own lunar midnight."""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import HERE, read, save

SITES = ("S14", "S15", "S16")
OFFSETS = (-1, 0, 1)
ORIGIN = datetime(1972, 1, 1)
YEAR = 365.2422


def midnights(stamps):
    import eclipse

    eclipse.kernels()
    offsets = np.arange(-96, 97)
    times = [
        (datetime.fromisoformat(t) + timedelta(hours=int(k))).isoformat()
        for t in stamps
        for k in offsets
    ]
    et = eclipse.spice.str2et(times)
    sun, _ = eclipse.spice.spkpos("SUN", et, "MOON_ME_DE440_ME421", "LT+S", "MOON")
    sun = sun / np.linalg.norm(sun, axis=1, keepdims=True)
    centers = []
    for site in SITES:
        lat, lon = np.deg2rad(eclipse.SITES[site][:2])
        up = [np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]
        altitude = (sun @ up).reshape(len(stamps), -1)
        centers.append(offsets[np.argmin(altitude, axis=1)])
    shifts = np.array(centers).T
    if np.any(shifts[:, 1] != 0) or np.any(abs(shifts) >= 96):
        raise ValueError("Check local minima")
    return shifts


def sample(records, centers, hours):
    values = np.full(centers.shape, np.nan)
    counts = np.zeros(centers.shape, dtype=int)
    for i, site in enumerate((14, 15, 16)):
        time, v = np.array(records[site]).T
        time += 1 / 96
        for row, col in np.ndindex(centers.shape[:2]):
            t = centers[row, col, i]
            lo, hi = np.searchsorted(time, [t - hours / 48, t + hours / 48])
            counts[row, col, i] = hi - lo
            if hi - lo >= hours:
                values[row, col, i] = np.median(v[lo:hi]) * np.log(10)
    return values, counts


def effects(t, y):
    z = (t - 31) / YEAR
    design = np.column_stack((np.ones(len(t)), np.cos(2 * np.pi * z), z))
    slopes = [np.linalg.lstsq(design[:, :k], y, rcond=None)[0][1] for k in (2, 3)]
    omitted = [
        np.linalg.lstsq(np.delete(design[:, :2], i, axis=0), np.delete(y, i), rcond=None)[0][1]
        for i in range(len(t))
    ]
    return np.round(100 * np.expm1(2 * np.array([*slopes, min(omitted), max(omitted)])), 5)


def analyse(records, stamps, shifts, hours, windows, scores):
    days = np.array([(datetime.fromisoformat(s) - ORIGIN).total_seconds() / 86400 for s in stamps])
    data = {}
    for clock, correction in [("utc", np.zeros_like(shifts)), ("local", shifts)]:
        centers = days[:, None, None] + np.array(OFFSETS)[None, :, None] + correction[:, None, :] / 24
        y, counts = sample(records, centers, hours)
        good = np.isfinite(y).all(axis=(1, 2))
        data[clock] = centers, y, good
        for i, j, k in np.ndindex(y.shape):
            n, value = counts[i, j, k], y[i, j, k]
            windows.append(
                [
                    stamps[i],
                    hours,
                    clock,
                    OFFSETS[j],
                    SITES[k],
                    correction[i, k],
                    n,
                    round(value, 9) if np.isfinite(value) else "",
                    int(good[i]),
                ]
            )
    shared = data["utc"][2] & data["local"][2]
    for clock, (t, y, valid) in data.items():
        for sample_name, complete in [("own", valid), ("matched", shared)]:
            for period, keep in [("all", complete), ("late", complete & (days >= 1096))]:
                if keep.sum() < 6:
                    continue
                tag = [hours, sample_name, clock, period]
                scores.extend(comparisons(tag, t[keep], y[keep]))


def comparisons(tag, t, y):
    for j, offset in enumerate(OFFSETS):
        v = y[:, j]
        center = t[:, j, 1]
        pairs = [(site, t[:, j, k], v[:, k]) for k, site in enumerate(SITES)]
        pairs.append(("ratio", center, v[:, 1] - v[:, [0, 2]].mean(axis=1)))
        pairs.append(("S15/S16", center, v[:, 1] - v[:, 2]))
        for site, x, z in pairs:
            yield [*tag, offset, site, len(x), *effects(x, z)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    folder = root.parents[4]
    sys.path[:0] = [str(root), str(folder / "geometry")]
    import night

    stamps = [r["utc"] for r in read(root / "midnights.csv") if r["utc"] >= "1972-04-22"]
    shifts = midnights(stamps)
    records, _ = night.load(folder)
    windows, scores = [], []
    for hours in (24, 6):
        analyse(records, stamps, shifts, hours, windows, scores)
    save(
        "local_clock.csv",
        [
            "utc",
            "hours",
            "clock",
            "offset_d",
            "station",
            "shift_h",
            "halfhours",
            "ln_rms",
            "complete",
        ],
        windows,
        args.check,
    )
    save(
        "local_clock_scores.csv",
        [
            "hours",
            "coverage",
            "clock",
            "period",
            "offset_d",
            "station",
            "n",
            "contrast_pct",
            "drift_pct",
            "omit_min_pct",
            "omit_max_pct",
        ],
        scores,
        args.check,
    )


if __name__ == "__main__":
    main()
