# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check the first contact time and the topocentric direction of each crest."""

import csv
from math import degrees

import numpy as np
import spiceypy as spice
from terrain import HERE, R, contacts, load, options, project, skyline, sun_position


def verify(args):
    sites, dawns = load(args.geometry.resolve(), args.horizon)
    with (HERE / "terrain.csv").open() as f:
        rows = list(csv.DictReader(f))
    for station, dates in dawns.items():
        subset = [r for r in rows if r["station"] == station]
        observer, profile = skyline(station, sites[station], args.cache)
        position = sun_position(observer)
        lat, lon, radius = observer
        site = spice.latrec(radius, lon, lat)
        max_dt = max_angle = 0.0
        for t, row in zip(dates, subset, strict=True):
            _, first, sun, crest = contacts(t, position, profile, stride=15)
            dt = abs(first - spice.str2et(row["first_light_utc"][:-1]))
            max_dt = max(dt, max_dt)
            az, alt, distance, height = crest
            phi, lam = project(lat, lon, az, distance / R)
            ridge = spice.latrec(R + height / 1000, np.radians(lam), np.radians(phi))
            ray = ridge - site
            center, _ = spice.spkcpo(
                "SUN", first, "J2000", "OBSERVER", "CN", site, "MOON", "MOON_ME_DE440_ME421"
            )
            base = spice.pxform("MOON_ME_DE440_ME421", "J2000", first)
            miss = abs(degrees(spice.vsep(base @ ray, center[:3]) - sun[2]))
            max_angle = max(miss, max_angle)
            if (
                dt > 0.501
                or miss > 0.000001
                or abs(degrees(alt) - float(row["crest_alt_deg"])) > 0.00001
            ):
                raise ValueError(f"{station} failed {row['radial_utc']}")
        print(
            station,
            len(dates),
            f"worst timing residual {max_dt:.6f} s",
            f"worst limb-angle residual {max_angle:.9f} degrees",
            flush=True,
        )


if __name__ == "__main__":
    verify(options())
