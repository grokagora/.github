# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Estimate first direct sunlight at Apollo PSE sites without seismic inputs."""

import argparse
import csv
import io
import runpy
from collections import defaultdict
from math import asin, atan2, cos, degrees, radians, sin
from pathlib import Path

import numpy as np
import sldem
import spiceypy as spice
from scipy.ndimage import map_coordinates
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
FRAME = "MOON_ME_DE440_ME421"
R = 1737.4
FIELDS = (
    "station",
    "radial_utc",
    "flat_limb_utc",
    "first_light_utc",
    "delay_s",
    "sun_az_deg",
    "sun_alt_deg",
    "sun_radius_deg",
    "crest_az_deg",
    "crest_alt_deg",
    "range_km",
    "crest_height_m",
    "site_height_m",
)
PROFILE = ("station", "az_deg", "alt_deg", "range_km", "crest_height_m")


def load(geometry, horizon):
    model = runpy.run_path(str(geometry / "eclipse.py"))
    for source in model["KERNELS"]:
        path = geometry / ".raw" / Path(source).name
        if not path.is_file():
            raise FileNotFoundError(path)
    model["kernels"]()
    dawns = defaultdict(list)
    with horizon.open() as f:
        for record in csv.DictReader(f):
            if record["event"] == "sunrise":
                dawns[record["station"]].append(spice.str2et(record["utc"][:-1]))
    if {s: len(v) for s, v in dawns.items()} != {"S14": 47, "S15": 46, "S16": 46}:
        raise ValueError("Unexpected sunrise list")
    return model["SITES"], dawns


def project(lat, lon, az, angle):
    phi = np.arcsin(sin(lat) * np.cos(angle) + cos(lat) * np.sin(angle) * np.cos(az))
    lam = lon + np.arctan2(
        np.sin(az) * np.sin(angle) * cos(lat), np.cos(angle) - sin(lat) * np.sin(phi)
    )
    return np.degrees(phi), np.degrees(lam)


def skyline(
    station,
    coords,
    cache,
    az_step=0.01,
    radial_step=0.015,
    start=0.06,
    observer_m=0,
    north_m=0,
    east_m=0,
    far_bias_m=0,
):
    grid, top, west = sldem.read(station, cache)
    lat = radians(coords[0]) + north_m / (1000 * R)
    lon = radians(coords[1]) + east_m / (1000 * R * cos(lat))

    def height(phi, lam):
        rows = (top - phi) * sldem.PPD - 0.5
        cols = (lam - west) * sldem.PPD - 0.5
        return map_coordinates(
            grid, [rows, cols], order=1, output=np.float64, mode="constant", cval=np.nan
        )

    ground = height(np.degrees([lat]), np.degrees([lon]))[0]
    observer = R + ground + observer_m / 1000
    stop = 97 if station == "S15" else 94
    angles = np.radians(np.arange(86.0, stop + az_step / 2, az_step))
    distance = np.arange(start, 150.000001, radial_step)
    arc = distance / R
    peaks = []
    for i in range(0, len(angles), 48):
        az = angles[i : i + 48, None]
        z = height(*project(lat, lon, az, arc))
        if not np.all(np.isfinite(z)):
            raise ValueError(f"{station} terrain outside crop")
        z[:, distance >= 0.5] += far_bias_m / 1000
        alt = np.arctan2((R + z) * np.cos(arc) - observer, (R + z) * np.sin(arc))
        j = np.argmax(alt, axis=1)
        ix = np.arange(len(j)), j
        peaks.append(np.column_stack((az, alt[ix], distance[j], z[ix] * 1000)))
    return (lat, lon, observer), np.vstack(peaks)


def sun_position(observer):
    lat, lon, radius = observer
    site = spice.latrec(radius, lon, lat)
    up = spice.vhat(site)
    east = np.array([-sin(lon), cos(lon), 0.0])
    north = np.cross(up, east)
    size = spice.bodvrd("SUN", "RADII", 3)[1][0]

    def position(et):
        state, _ = spice.spkcpo("SUN", et, FRAME, "OBSERVER", "CN", site, "MOON", FRAME)
        unit, dist = spice.unorm(state[:3])
        return atan2(unit @ east, unit @ north), asin(unit @ up), asin(size / dist)

    return position


def clearance(sun, profile):
    az, alt, radius = sun
    # Maximize the dot product with the solar center over every visible ray.
    # A direct ray is possible as soon as the angular separation is <= solar radius.
    lo, hi = np.searchsorted(profile[:, 0], [az - radians(0.35), az + radians(0.35)])
    if lo == 0 or hi == len(profile) or cos(alt) * sin(radians(0.35)) <= sin(radius):
        raise ValueError(f"Solar limb not bracketed at azimuth {degrees(az)}")
    a = sin(alt)
    b = cos(alt) * np.cos(az - profile[lo:hi, 0])
    angle = np.maximum(profile[lo:hi, 1], np.arctan2(a, b))
    alignment = a * np.sin(angle) + b * np.cos(angle)
    j = np.argmax(alignment)
    return alignment[j] - cos(radius), lo + j


def contacts(t, position, profile, stride=120):
    def flat(et):
        _, alt, radius = position(et)
        return alt + radius

    def residual(et):
        return clearance(position(et), profile)[0]

    limb = brentq(flat, t - 3600, t)
    # A positive skyline guarantees that no direct light precedes the flat limb.
    if min(profile[:, 1]) <= 0 or residual(limb) >= 0:
        raise ValueError("Expected occultation at flat-limb crossing")
    for seconds in range(stride, 24 * 3600 + 1, stride):
        right = limb + seconds
        if residual(right) >= 0:
            first = brentq(residual, right - stride, right, xtol=0.001)
            sun = position(first)
            return limb, first, sun, profile[clearance(sun, profile)[1]]
    raise ValueError(f"No dawn for {utc(t)}")


def utc(t):
    return spice.et2utc(t, "ISOC", 0) + "Z"


def results(name, observer, profile, dates):
    position = sun_position(observer)
    for t in dates:
        limb, first, sun, crest = contacts(t, position, profile)
        yield (
            name,
            utc(t),
            utc(limb),
            utc(first),
            round(first - t),
            *(f"{degrees(v):.5f}" for v in (*sun, *crest[:2])),
            f"{crest[2]:.3f}",
            f"{crest[3]:.2f}",
            f"{(observer[2] - R) * 1000:.2f}",
        )


def save(name, header, rows, check):
    path = HERE / name
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    if check:
        if path.read_text() != output.getvalue():
            raise ValueError(f"Changed output {path.name}")
    else:
        path.write_text(output.getvalue())


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, default=HERE)
    parser.add_argument("--horizon", type=Path, default=HERE / "horizon.csv")
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    args = options()
    sites, dates = load(args.geometry.resolve(), args.horizon)
    terrain, crests = [], []
    for name in sorted(dates):
        observer, profile = skyline(name, sites[name], args.cache)
        terrain.extend(results(name, observer, profile, dates[name]))
        for az, alt, distance, height in profile:
            crests.append(
                (
                    name,
                    f"{degrees(az):.2f}",
                    f"{degrees(alt):.5f}",
                    f"{distance:.3f}",
                    f"{height:.2f}",
                )
            )
    save("terrain.csv", FIELDS, sorted(terrain, key=lambda x: x[1]), args.check)
    save("crests.csv", PROFILE, crests, args.check)
