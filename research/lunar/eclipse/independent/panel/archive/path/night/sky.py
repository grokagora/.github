"""Move the seismic sampling window across the lunar night and compare sky geometry."""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
from receivers import HERE, save

FRAME = "MOON_ME_DE440_ME421"
YEAR = 365.2422
START = datetime(1972, 1, 1)
OFFSETS = (-4, 0, 4)
NAMES = (
    "log10_rms_residual",
    "feb",
    "south",
    "earth_range",
    "earth_lat_sin",
    "earth_lon_sin",
    "sun_lat_sin",
    "solar_flux",
)


def samples(root, eclipse, night, hours):
    records, events = night.load(root.parents[4])
    times, levels = np.array(records[15]).T
    clear = np.min(abs(np.floor(times[:, None]) - events), axis=1) > 1
    epochs = [eclipse.et(night.stamp(t + 1 / 96)) for t in times]
    sun = eclipse.spice.spkpos("SUN", epochs, FRAME, "NONE", "MOON")[0]
    lon = np.deg2rad(eclipse.SITES["S15"][1])
    phase = np.unwrap(lon - np.arctan2(sun[:, 1], sun[:, 0])) / (2 * np.pi)
    z = night.residual(phase, levels, (times < 1096) & clear)
    with (root / "midnights.csv").open() as fp:
        stamps = [r["utc"] for r in csv.DictReader(fp) if r["utc"] >= "1972-04-22"]
    for stamp in stamps:
        c = (datetime.fromisoformat(stamp) - START).total_seconds() / 86400
        windows = []
        for offset in OFFSETS:
            t = c + offset
            take = (times >= t - hours / 48) & (times < t + hours / 48) & clear
            if take.sum() < hours:
                break
            windows.append((stamp, offset, t, int(take.sum()), np.median(z[take])))
        if len(windows) == len(OFFSETS):
            yield from windows


def features(days, eclipse, night):
    epochs = [eclipse.et(night.stamp(t)) for t in days]
    earth = eclipse.spice.spkpos("EARTH", epochs, FRAME, "NONE", "MOON")[0]
    moon = eclipse.spice.spkpos("MOON", epochs, "IAU_EARTH", "NONE", "EARTH")[0]
    sun = eclipse.spice.spkpos("SUN", epochs, FRAME, "NONE", "MOON")[0]
    radius = np.linalg.norm(earth, axis=1)
    distance = np.linalg.norm(sun, axis=1)
    return np.column_stack(
        (
            np.cos(2 * np.pi * (days - 31) / YEAR),
            -moon[:, 2] / radius,
            radius,
            earth[:, 2] / radius,
            earth[:, 1] / np.hypot(earth[:, 0], earth[:, 1]),
            sun[:, 2] / distance,
            (149597870.7 / distance) ** 2,
        )
    )


def center(values, years):
    z = values.copy()
    for year in np.unique(years):
        use = years == year
        z[use] -= z[use].mean(axis=0)
    return z


def statistics(data, years, days):
    phase = 2 * np.pi * days / YEAR
    X = center(np.column_stack((np.cos(phase), np.sin(phase))), years)
    detrended = center(data, years)
    corr = np.corrcoef(detrended.T)[0, 1:]
    a, b = np.linalg.lstsq(X, detrended, rcond=None)[0]
    peaks = np.arctan2(b, a) * YEAR / (2 * np.pi)
    return [*corr, peaks[0], peaks[2]]


def run(root, hours, eclipse, night, windows, results):
    stamp, offset, t, n, y = zip(*samples(root, eclipse, night, hours))
    years = np.array([int(s[:4]) for s in stamp])
    days = np.array(t)
    data = np.column_stack((y, features(days, eclipse, night)))
    for i, obs in enumerate(data):
        windows.append([stamp[i], hours, offset[i], n[i], *(round(v, 9) for v in obs)])
    for label, subset in [("all", years > 0), ("early", years < 1975), ("later", years >= 1975)]:
        for delta in OFFSETS:
            use = subset & (np.array(offset) == delta)
            vals = statistics(data[use], years[use], days[use])
            results.append([label, hours, delta, use.sum(), *(round(v, 6) for v in vals)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path[:0] = [str(root), str(root.parents[4] / "geometry")]
    import eclipse

    import night

    eclipse.kernels()
    windows, results = [], []
    for hours in (24, 6):
        run(root, hours, eclipse, night, windows, results)
    save("sky.csv", ["midnight_utc", "hours", "day_offset", "halfhours", *NAMES], windows, args.check)
    save(
        "sky_scores.csv",
        [
            "interval",
            "hours",
            "day_offset",
            "n",
            *[f"{name}_r" for name in NAMES[1:]],
            "peak_day0",
            "south_peak_day0",
        ],
        results,
        args.check,
    )


if __name__ == "__main__":
    main()
