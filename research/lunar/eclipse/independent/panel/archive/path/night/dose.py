# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Compare lunar night residuals with preceding and following direct solar exposure."""

import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

from night import HERE, SPLIT, START, center, save, stamp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eclipse", type=Path, default=HERE.parents[4])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(args.eclipse / "geometry"))
    import eclipse

    eclipse.kernels()
    grid = np.arange(0, (datetime(1977, 11, 1) - START).days, 0.125)
    epochs = eclipse.spice.str2et([stamp(t).isoformat() for t in grid])
    sun, _ = eclipse.spice.spkpos("SUN", epochs, "MOON_ME_DE440_ME421", "LT+S", "MOON")
    distance = np.linalg.norm(sun, axis=1)
    flux = (149597870.7 / distance) ** 2

    with (HERE / "nights.csv").open() as source:
        nights = list(csv.DictReader(source))
    results = []
    for site in (14, 15, 16):
        phi, lam = np.deg2rad(eclipse.SITES[f"S{site}"][:2])
        normal = np.array([np.cos(phi) * np.cos(lam), np.cos(phi) * np.sin(lam), np.sin(phi)])
        up = np.maximum(0, np.sum(sun * normal, axis=1) / distance)
        data = [row for row in nights if int(row["site"]) == site]
        years = np.array([int(row["median_date"][:4]) for row in data])
        times = np.array(
            [
                (datetime.fromisoformat(row["midnight_utc"][:-1]) - START).total_seconds() / 86400
                for row in data
            ]
        )
        y = np.array([float(row["centered_dex"]) for row in data])
        for name, profile in [("direct", up * flux), ("fixed_distance", up), ("hours", up > 0)]:
            for label, direction in [("before", -1), ("after", 1)]:
                # The nearest illuminated interval lies between consecutive local midnights.
                x = np.empty(len(times))
                for i, t in enumerate(times):
                    delta = (grid - t) * direction
                    x[i] = 3 * profile[(delta > 0) & (delta <= 29.530588)].sum()
                x = center(x, years, times, False)
                train = years < SPLIT
                correlations = [np.corrcoef(x[m], y[m])[0, 1] for m in (train, ~train)]
                results.append([site, name, label, *(f"{r:.6f}" for r in correlations)])
    save("dose.csv", "site solar_proxy interval train_r test_r", results, args.check)


if __name__ == "__main__":
    main()
