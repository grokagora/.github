"""Cross-track motion of an Earth-facing antenna relative to the solar ray."""

import argparse
import csv
from math import asin, cos, degrees, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
INCH = 0.0254
HELIX = 23 * INCH
LAUNCHER_BOUND = hypot(2.5, 2) * INCH
LEVEL_OFFSET = 3.5 * INCH
TUBE_RADIUS = 0.75 * INCH
CHECKS = [
    (14, "12:00", 0, -3.64398, -17.47748),
    (15, "17:10", 0.75, 26.13407, 3.62981),
    (15, "17:28", 0.75, 26.13407, 3.62981),
]


def rays(sun):
    with sun.open() as fp:
        rows = list(csv.DictReader(fp))
    for site, start, fraction, lat, lon in CHECKS:
        i = next(i for i, r in enumerate(rows) if int(r["site"]) == site and r["utc"].endswith(start))
        a, b = [float(r["az_deg"]) for r in rows[i : i + 2]]
        az = radians(a + (b - a) * fraction)
        phi, lam = radians(lat), radians(lon)
        # Nominal mean Earth lies over lunar zero latitude and longitude.
        east, north = -sin(lam), -sin(phi) * cos(lam)
        transverse = east * cos(az) - north * sin(az)
        angle = asin(transverse)
        for south, yaw in [(0.68, 0), (0.50, 5)]:
            # Positive is on the mast side of the projected line from the detector.
            relative = az + radians(yaw)
            mast = 0.68 * cos(relative) + south * sin(relative)
            for error in [0.7, 5, 15]:
                # Bound every direction in a cone, including the worst orientation.
                slope = sin(angle - radians(error))
                near = min(0, slope * HELIX)
                shift = min(mast - LAUNCHER_BOUND, mast + near - TUBE_RADIUS)
                values = [
                    degrees(az),
                    transverse,
                    degrees(angle),
                    HELIX * transverse,
                    south,
                    yaw,
                    mast,
                    mast - LEVEL_OFFSET,
                    error,
                    slope,
                    shift,
                ]
                yield [site, start, *(f"{v:.6f}" for v in values)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sun", type=Path, default=HERE / "sun.csv")
    args = parser.parse_args()
    with (HERE / "antenna.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "site",
                "utc_min",
                "az_deg",
                "cross_per_m",
                "angle_deg",
                "tip_change_m",
                "south_m",
                "yaw_deg",
                "mast_m",
                "level_min_m",
                "cone_deg",
                "min_cross_per_m",
                "base_shift_m",
            ]
        )
        out.writerows(rays(args.sun))


if __name__ == "__main__":
    main()
