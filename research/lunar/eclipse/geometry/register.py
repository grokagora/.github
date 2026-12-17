# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1", "pillow==13.0.0"]
# ///
"""Locate the July 1975 Apollo 15 dawn sightline in a 1971 ALSEP panorama frame."""

import argparse
import csv
import hashlib
import json
import runpy
import subprocess
from math import cos, radians, sin
from pathlib import Path

import numpy as np
import sldem
from PIL import Image
from scipy.ndimage import map_coordinates, median_filter
from scipy.optimize import least_squares
from terrain import HERE, R, project

FRAME = "AS15-82-11055.jpg"
URL = "https://www.apollojournals.org/alsj/a15/" + FRAME
DIGEST = "465321f85aeb0d3d88ddde0decf056062427da24265e101577075d8fe58f41e6"
CX, CY = 452, 455


def photograph(cache):
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / FRAME
    if not path.exists():
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "--max-time",
                "30",
                "--max-filesize",
                "300000",
                "-o",
                str(path),
                URL,
            ],
            check=True,
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError(f"Unexpected {FRAME} scan")
    with Image.open(path) as image:
        gray = np.asarray(image.convert("L"), dtype=float)
    smooth = median_filter(gray, size=5)
    sky = np.median(smooth[50:130], axis=0)
    y = np.argmax(smooth[130:500] > sky + 30, axis=0) + 130
    return np.arange(len(y)), y


def skyline(site, cache, north=0, east=0):
    grid, top, west = sldem.read("S15", cache)
    lat = radians(site[0]) + north / (1000 * R)
    lon = radians(site[1]) + east / (1000 * R * cos(lat))

    def radius(phi, lam):
        ij = [(top - phi) * sldem.PPD - 0.5, (lam - west) * sldem.PPD - 0.5]
        return R + map_coordinates(
            grid, ij, output=np.float64, order=1, mode="constant", cval=np.nan
        )

    observer = radius(*np.degrees([[lat], [lon]]))[0]
    # The saved terrain strip limits the range at off-axis bearings.
    arc = np.arange(0.06, 110, 0.015) / R
    angles = np.arange(60.0, 122.01, 0.04)
    peaks = []
    for i in range(0, len(angles), 48):
        az = np.radians(angles[i : i + 48, None])
        z = radius(*project(lat, lon, az, arc))
        alt = np.arctan2(z * np.cos(arc) - observer, z * np.sin(arc))
        peaks.extend(np.degrees(np.nanmax(alt, axis=1)))
    return angles, np.array(peaks)


def angles(camera, x, y):
    az, pitch, roll, focal = camera
    b, g = radians(pitch), radians(roll)
    u, v = x - CX, CY - y
    right = u * cos(g) - v * sin(g)
    up = v * cos(g) + u * sin(g)
    along = focal * cos(b) - up * sin(b)
    height = focal * sin(b) + up * cos(b)
    return (
        az + np.degrees(np.arctan2(right, along)),
        np.degrees(np.arctan2(height, np.hypot(right, along))),
    )


def pixel(camera, azimuth, altitude):
    az, pitch, roll, focal = camera
    a, e, b, g = map(radians, (azimuth - az, altitude, pitch, roll))
    forward = cos(e) * cos(a) * cos(b) + sin(e) * sin(b)
    right = focal * cos(e) * sin(a) / forward
    up = focal * (sin(e) * cos(b) - cos(e) * cos(a) * sin(b)) / forward
    return CX + right * cos(g) + up * sin(g), CY + right * sin(g) - up * cos(g)


def align(x, y, profile, row):
    valid = (x > 24) & (x < 880)
    test = valid & (x >= 430) & (x <= 625)
    fit = valid & ~test

    def residual(camera):
        az, alt = angles(camera, x, y)
        return np.radians(alt - np.interp(az, *profile)) * camera[3]

    trials = [
        least_squares(
            lambda p: residual(p)[fit],
            (a, -5, 3, 1040),
            bounds=([84, -15, -12, 820], [99, 5, 12, 1200]),
            loss="soft_l1",
            f_scale=2,
        )
        for a in range(85, 99, 3)
    ]
    result = min(trials, key=lambda r: r.cost)
    camera = result.x
    az, _ = angles(camera, x, y)
    if (
        not result.success
        or az[valid].min() < profile[0][0]
        or az[valid].max() > profile[0][-1]
    ):
        raise ValueError("Check orientation and coverage")
    tx, ty = pixel(camera, float(row["crest_az_deg"]), float(row["crest_alt_deg"]))
    if not test[round(tx)]:
        raise ValueError("Registration target outside omitted strip")
    error = np.abs(residual(camera))
    print("Center az, pitch, roll, focal px", np.round(camera, 3))
    print(
        "Median angular residual × focal length in px, fit and omitted strip",
        np.round([np.median(error[fit]), np.median(error[test])], 2),
    )
    print(f"Contact ({tx:.2f}, {ty:.2f})  edge y={np.interp(tx, x, y):.2f}")

    return camera


def sightlines(camera, x, y):
    records = []
    with (HERE / "terrain.csv").open() as fp:
        for record in csv.DictReader(fp):
            if record["station"] != "S15":
                continue
            az = float(record["crest_az_deg"])
            tx, ty = pixel(camera, az, float(record["crest_alt_deg"]))
            if not 430 <= tx <= 625:
                raise ValueError("Check sightlines in omitted region")
            records.append(
                {
                    "utc": record["first_light_utc"],
                    "delay": int(record["delay_s"]),
                    "x": round(float(tx), 2),
                    "y": round(float(ty), 2),
                    "edge": round(float(np.interp(tx, x, y)), 2),
                    "az": az,
                }
            )
    return json.dumps(records, separators=(",", ":"), allow_nan=False) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--offsets", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sites = runpy.run_path(str(args.geometry.resolve() / "eclipse.py"))["SITES"]
    with (HERE / "terrain.csv").open() as f:
        dawn = next(
            row
            for row in csv.DictReader(f)
            if row["station"] == "S15" and row["radial_utc"].startswith("1975-07-")
        )
    x, y = photograph(args.cache)
    origins = [(0, 0)]
    if args.offsets:
        origins.extend([(30, 0), (-30, 0), (0, 30), (0, -30)])
    for north, east in origins:
        print(f"Observer shift north {north} m, east {east} m")
        camera = align(x, y, skyline(sites["S15"], args.cache, north, east), dawn)
        if north == east == 0:
            text = sightlines(camera, x, y)
            dest = HERE / "sightlines.json"
            if args.check:
                if text != dest.read_text():
                    raise ValueError("Check sightlines.json")
            else:
                dest.write_text(text)
