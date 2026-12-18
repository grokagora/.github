"""Re-anchor Hadley nights to the last and first sunlight over local terrain."""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import read, save
from scipy.ndimage import map_coordinates
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
DAY = 86400
DELAY = 29.530588 / 4
ORIGIN = datetime(1972, 1, 1)
OFFSETS = (-2, 0, 2)
CLOCKS = ("midnight", "dusk_level", "dusk_regional", "dusk_local", "dawn_level", "dawn_terrain")
WEST = "87946ad10d9d587acd00709abe95e80bfc94fa32c75fa6cb81487ab9eddd730b"


def western_profile(observer, cache):
    import sldem
    import terrain

    tile, north, west, _, _, label = sldem.CROPS["S15"]
    sldem.CROPS["west"] = tile, north, west, (1607, 2463, 0, 1880), WEST, label
    grid, top, left = sldem.read("west", cache)
    lat, lon, radius = observer
    az = np.deg2rad(np.arange(-96, -84, 0.01))
    distance = np.arange(0.06, 95, 0.015)
    arc = distance / terrain.R
    result = []
    for i in range(0, len(az), 48):
        rays = az[i : i + 48]
        phi, lam = terrain.project(lat, lon, rays[:, None], arc)
        cells = [(top - phi) * sldem.PPD - 0.5, (lam - left) * sldem.PPD - 0.5]
        h = map_coordinates(grid, cells, order=1, output=np.float64, cval=np.nan)
        if not np.all(np.isfinite(h)):
            raise ValueError("West crop too small")
        r = terrain.R + h
        alt = np.arctan2(r * np.cos(arc) - radius, r * np.sin(arc))
        j = np.argmax(alt, axis=1)
        result.append(np.column_stack((rays, alt.max(axis=1), distance[j])))
    return np.vstack(result)


def contacts(root, cache, dates):
    import eclipse
    import nac
    import terrain

    eclipse.kernels()
    site, east = terrain.skyline("S15", eclipse.SITES["S15"], root.parents[4] / "geometry" / ".raw")
    west = western_profile(site, cache)
    _, _, local = nac.near(
        "S15", eclipse.SITES["S15"], root.parents[4] / "geometry" / ".raw", west[:, 0]
    )
    combined = np.column_stack((west[:, 0], np.maximum(west[:, 1], np.deg2rad(local))))
    position = terrain.sun_position(site)

    # Reverse time so the first-light search finds the final visible limb at sunset.
    def reverse(et):
        return position(-et)

    for date in dates:
        t = eclipse.spice.str2et(date)
        dusk = brentq(lambda et: position(et)[1], t - 10 * DAY, t - 5 * DAY)
        dawn = brentq(lambda et: position(et)[1], t + 5 * DAY, t + 10 * DAY)
        _, last, _, crest = terrain.contacts(-dusk, reverse, west)
        _, near, _, obstacle = terrain.contacts(-dusk, reverse, combined)
        _, first, _, _ = terrain.contacts(dawn, position, east)
        yield [
            date,
            *[terrain.utc(et) for et in (dusk, -last, -near, dawn, first)],
            round(np.degrees(crest[0]) % 360, 3),
            round(np.degrees(crest[1]), 4),
            round(crest[2], 3),
            round(np.degrees(obstacle[1]), 4),
        ]


def sample(times, signal, centers, hours):
    out = []
    for c in centers:
        i, j = np.searchsorted(times, [c - hours / 48, c + hours / 48])
        if j - i < hours:
            return None
        out.append([j - i, (np.median(times[i:j]) - c) * 24, np.median(signal[i:j])])
    return np.array(out)


def slope(x, y):
    return np.polyfit(x, y, 1)[0]


def score(x, dt, data, years):
    # Use the same two flanking windows for the decline estimate under every clock.
    decline = np.mean(data[:, 2, 0, 2] - data[:, 0, 0, 2]) / 4
    for i, offset in enumerate(OFFSETS):
        for j, clock in enumerate(CLOCKS):
            y = data[:, i, j, 2]
            r = np.corrcoef(x, y)[0, 1]
            beta = slope(x, y)
            leave = [slope(x[years != year], y[years != year]) for year in np.unique(years)]
            shift = 2 * slope(x, dt[:, j])
            sampling = 2 * slope(x, data[:, i, j, 1])
            contrasts = 100 * np.expm1(2 * np.array([beta, min(leave), max(leave)]))
            # If driven by elapsed darkness, what would the clock shift alone produce at midnight?
            predicted = 100 * np.expm1(-decline * shift / 24) if clock.startswith("dusk") else ""
            yield [
                offset,
                clock,
                len(x),
                round(r, 6),
                *np.round(contrasts, 4),
                round(shift, 4),
                round(sampling, 4),
                round(decline, 6),
                round(predicted, 4) if predicted != "" else "",
            ]


def analyse(geometry, times, signal, hours, values, results):
    dates = []
    selected = []
    for row in geometry:
        t = [(datetime.fromisoformat(x.rstrip("Z")) - ORIGIN).total_seconds() / DAY for x in row[:6]]
        centers = t + np.array([0, DELAY, DELAY, DELAY, -DELAY, -DELAY])
        windows = [sample(times, signal, centers + d, hours) for d in OFFSETS]
        if any(w is None for w in windows):
            continue
        selected.append(windows)
        dates.append(centers)
        for offset, entries in zip(OFFSETS, windows):
            for clock, (n, delta, y) in zip(CLOCKS, entries):
                values.append([row[0], hours, offset, clock, int(n), round(delta, 6), round(y, 9)])

    days = np.array(dates)
    data = np.array(selected)
    x = np.cos(2 * np.pi * (days[:, 0] - 31) / 365.2422)
    years = np.array([(ORIGIN + timedelta(days=t)).year for t in days[:, 0]])
    dt = (days - days[:, :1]) * 24
    for label, keep in [("all", years > 0), ("early", years < 1975), ("later", years >= 1975)]:
        for record in score(x[keep], dt[keep], data[keep], years[keep]):
            results.append([label, hours, *record])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--west-cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    folder = root.parents[4]
    sys.path[:0] = [str(root), str(folder / "geometry")]
    import night

    dates = [r["utc"] for r in read(root / "midnights.csv") if r["utc"] >= "1972-04-22"]
    geometry = list(contacts(root, args.west_cache or root / ".raw", dates))
    dawns = {
        r["first_light_utc"] for r in read(folder / "geometry/terrain.csv") if r["station"] == "S15"
    }
    if len(dawns & {r[5] for r in geometry}) != 46:
        raise ValueError("Check terrain dawns")
    records, events = night.load(folder)
    t, y = np.array(records[15]).T
    clear = np.min(abs(np.floor(t[:, None]) - events), axis=1) > 1
    values, results = [], []
    for hours in (24, 12, 6):
        analyse(geometry, t[clear] + 1 / 96, y[clear] * np.log(10), hours, values, results)
    save(
        "twilight.csv",
        [
            "midnight",
            "sunset",
            "last_regional",
            "last_local",
            "sunrise",
            "first_light",
            "regional_az",
            "regional_alt",
            "regional_km",
            "local_alt",
        ],
        geometry,
        args.check,
    )
    save(
        "twilight_windows.csv",
        ["midnight", "hours", "offset", "clock", "halfhours", "median_delay_h", "ln_rms"],
        values,
        args.check,
    )
    save(
        "twilight_scores.csv",
        [
            "period",
            "hours",
            "offset",
            "clock",
            "n",
            "r",
            "contrast_pct",
            "omit_year_min_pct",
            "omit_year_max_pct",
            "clock_shift_h",
            "median_delay_shift_h",
            "log_decline_day",
            "timing_only_pct",
        ],
        results,
        args.check,
    )


if __name__ == "__main__":
    main()
