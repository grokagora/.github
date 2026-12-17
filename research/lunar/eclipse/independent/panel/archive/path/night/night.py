# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Measure the annual component of Apollo short-period energy after solar-phase adjustment."""

import argparse
import csv
import gzip
import io
import sys
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
START = datetime(1972, 1, 1)
YEAR = 365.2422
SPLIT = 1975
TAU = 2 * np.pi


def stamp(day):
    return START + timedelta(days=float(day))


def load(root):
    rows = {14: [], 15: [], 16: []}
    for name in ("earlier", "halfhours"):
        with gzip.open(root / f"{name}.csv.gz", "rt") as source:
            for row in csv.DictReader(source):
                if int(row["blocks"]) != 180 or not row["energy"]:
                    continue
                energy = float(row["energy"])
                if energy <= 0:
                    continue
                t = (datetime.fromisoformat(row["utc"]) - START).total_seconds() / 86400
                rows[int(row["station"])].append((t, np.log10(energy)))
    with (root / "moons.csv").open() as source:
        events = [
            (datetime.fromisoformat(r["full_moon_ut"]) - START).days
            for r in csv.DictReader(source)
            if r["kind"]
        ]
    return rows, np.array(events)


def sunlight(root):
    sys.path.insert(0, str(root / "geometry"))
    import eclipse

    eclipse.kernels()
    grid = np.arange(0, (datetime(1977, 10, 2) - START).days, 0.125)
    epochs = eclipse.spice.str2et([stamp(t).isoformat() for t in grid])
    sun, _ = eclipse.spice.spkpos("SUN", epochs, "MOON_ME_DE440_ME421", "LT+S", "MOON")
    lat = np.arcsin(sun[:, 2] / np.linalg.norm(sun, axis=1))
    lon = np.unwrap(np.arctan2(sun[:, 1], sun[:, 0]))
    for site in (14, 15, 16):
        phi, lam = np.deg2rad(eclipse.SITES[f"S{site}"][:2])
        yield site, grid, lat, lam - lon, phi


def groups(keys, values, minimum=1):
    order = np.argsort(keys)
    ids, indices, counts = np.unique(keys[order], return_index=True, return_counts=True)
    for key, i, count in zip(ids, indices, counts):
        if count >= minimum:
            yield key, np.median(values[order[i : i + count]]), count


def residual(phase, energy, train):
    slot = ((phase % 1) * 48).astype(int)
    levels = {k: m for k, m, _ in groups(slot[train], energy[train])}
    return energy - np.array([levels[k] for k in slot])


def center(values, years, times, trend):
    result = values.copy()
    for year in np.unique(years):
        mask = years == year
        result[mask] -= result[mask].mean(axis=0)
        if trend:
            t = times[mask] - times[mask].mean()
            slope = np.tensordot(t, result[mask], axes=1) / np.sum(t * t)
            result[mask] -= np.multiply.outer(t, slope)
    return result


def harmonic(x, y):
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    day = (np.arctan2(beta[1], beta[0]) % TAU) * YEAR / TAU
    return beta, np.hypot(*beta), day


def rotations(y, prediction, years):
    # Shift whole-night observations together within each calendar year.
    curves = []
    for year in np.unique(years):
        keep = years == year
        a, b = y[keep], prediction[keep]
        curves.append([np.sum(np.roll(a, i) * b) for i in range(len(a))])
    scores = np.array([sum(v) for v in product(*curves)])
    return np.count_nonzero(scores >= scores[0]), len(scores)


def model(summary, site, label, times, values, intercepts=False, trend=False):
    years = np.array([stamp(day).year for day in times])
    angle = times * TAU / YEAR
    design = np.column_stack((np.cos(angle), np.sin(angle)))
    y = center(values, years, times, trend)
    if intercepts:
        design = center(design, years, times, trend)
    test = years >= SPLIT
    beta, amplitude, peak = harmonic(design[~test], y[~test])
    _, late_amp, late_peak = harmonic(design[test], y[test])
    predicted = np.sum(design * beta, axis=1)
    r = np.corrcoef(y[test], predicted[test])[0, 1]
    shift = rotations(y[test], predicted[test], years[test]) if intercepts else ("", "")
    summary.append(
        [
            site,
            label,
            sum(~test),
            sum(test),
            *[f"{v:.6f}" for v in (amplitude, peak, r, late_amp, late_peak)],
            *shift,
        ]
    )
    return y, predicted


def analyze(rows, events, geometry, summary, nights):
    site, grid, lat, angle, phi = geometry
    t, energy = np.array(rows[site]).T
    day = t.astype(int)
    train = t < (datetime(SPLIT, 1, 1) - START).days
    clear = np.min(abs(day[:, None] - events), axis=1) > 1
    mid = t + 1 / 96
    sub = np.interp(mid, grid, lat)
    hour = np.interp(mid, grid, angle)
    elev = np.rad2deg(np.arcsin(np.sin(phi) * np.sin(sub) + np.cos(phi) * np.cos(sub) * np.cos(hour)))
    dark, bright = elev <= -20, elev >= 20
    edge = abs(elev) < 20

    def daily(label, z, keep, minimum=1):
        times, values, _ = zip(*groups(day[keep], z[keep], minimum))
        model(summary, site, label, np.array(times), np.array(values))

    all_rows = np.ones(len(t), dtype=bool)
    daily("fixed_month", residual(t / 29.530588, energy, train), all_rows)
    z = residual(hour / TAU, energy, train)
    for label, keep in [
        ("all", all_rows),
        ("deep", dark),
        ("bright", bright),
        ("dawn", edge & (np.sin(hour) < 0)),
        ("dusk", edge & (np.sin(hour) >= 0)),
    ]:
        daily(label, z, keep)

    z = residual(hour / TAU, energy, train & clear)
    for label, keep in [
        ("deep_clean", dark),
        ("bright_clean", bright),
        ("below_50_clean", elev <= -50),
        ("below_60_clean", elev <= -60),
    ]:
        daily(label, z, keep & clear, 12)

    keep = dark & clear
    cycle = np.floor(hour / TAU).astype(int)
    ids, values, counts = zip(*groups(cycle[keep], z[keep], 120))
    times = np.array([int(np.median(t[keep & (cycle == c)])) for c in ids])
    values = np.array(values)
    outcome, pred = model(summary, site, "one_per_night", times, values)
    model(summary, site, "night_year_intercepts", times, values, True)
    model(summary, site, "night_year_trends", times, values, True, True)
    for c, t0, n, v, y, p in zip(ids, times, counts, values, outcome, pred):
        midnight = np.interp((c + 0.5) * TAU, angle, grid)
        local = stamp(midnight).isoformat(timespec="seconds") + "Z"
        date = stamp(t0).date()
        raw = np.median(energy[keep & (cycle == c)])
        nights.append(
            [
                site,
                local,
                date,
                "test" if date.year >= SPLIT else "train",
                n,
                f"{raw:.8f}",
                f"{v:.8f}",
                f"{y:.8f}",
                f"{p:.8f}",
            ]
        )


def save(name, header, rows, check):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    data = output.getvalue().encode()
    file = HERE / name
    if check:
        if file.read_bytes() != data:
            raise ValueError(f"{name} differs")
    else:
        file.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eclipse", type=Path, default=HERE.parents[4])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows, events = load(args.eclipse)
    summary, nights = [], []
    for geometry in sunlight(args.eclipse):
        analyze(rows, events, geometry, summary, nights)
    save(
        "annual.csv",
        "site sample train_n test_n train_dex train_peak_day0 test_r test_dex test_peak_day0 rotations_ge rotations_n",
        summary,
        args.check,
    )
    save(
        "nights.csv",
        "site midnight_utc median_date split half_hours log10_energy residual_dex centered_dex prediction_dex",
        nights,
        args.check,
    )


if __name__ == "__main__":
    main()
