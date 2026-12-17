# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Generate the June 1974 eclipse player from the verified kernels and local curves.

The view is orthographic from the sub-Earth direction at 22:16 UTC, lunar north up.
The sphere uses a 1,737.4 km radius. Per-site percentages use the site's height
and full conic calculation in eclipse.py. Elsewhere the player approximates the
Earth limb as a circle with the apparent radius in the direction of the Sun.
"""

import argparse
import csv
from datetime import datetime, timedelta
import json
from pathlib import Path

from eclipse import HERE, SITES, area, conic, et, kernels, np, spice

START = datetime(1974, 6, 4, 19)
PEAK = datetime(1974, 6, 4, 22, 16)
FRAME = "MOON_ME_DE440_ME421"


def vectors(time):
    epoch = et(time)
    args = epoch, "J2000", "CN", "MOON"
    earth, light = spice.spkpos("EARTH", *args)
    sun, _ = spice.spkpos("SUN", *args)
    pole = spice.pxform("J2000", "IAU_EARTH", epoch - light)[2]
    rotation = spice.pxform("J2000", FRAME, epoch)
    return rotation @ earth, rotation @ sun, rotation @ pole


def preview(site, earth, sun, pole):
    e, de = spice.unorm(earth - site)
    s, ds = spice.unorm(sun - site)
    d = spice.vsep(e, s)
    axis = spice.vhat(s - (s @ e)*e)
    radius = np.sqrt(6378.1366**2 + (6356.7519**2 - 6378.1366**2)*(pole @ axis)**2)
    a, b = np.arcsin(radius/de), np.arcsin(695700/ds)
    if d <= a-b:
        return 1.
    if d >= a+b:
        return 0.
    x = (d*d + b*b - a*a)/(2*d*b)
    y = (d - x*b)/a
    return (np.arccos(x) + (a/b)**2*np.arccos(y) - d/b*np.sqrt(1-x*x))/np.pi


def data():
    facing = spice.vhat(vectors(PEAK)[0])
    east = spice.ucrss([0., 0., 1.], facing)
    basis = np.stack((facing, east, np.cross(facing, east)))
    sites = {}
    for name in ("S14", "S15", "S16"):
        lat, lon, _, _ = SITES[name]
        point = spice.latrec(1., np.radians(lon), np.radians(lat))
        sites[name] = np.round((basis @ point)[1:], 8).tolist()
    with (HERE / "curves.csv").open() as source:
        curves = {(r["utc"], r["station"]): float(r["fraction"])
                  for r in csv.DictReader(source) if r["date"] == "1974-06-04"}
    # Test the display approximation on a grid extending to the projected limb.
    grid = [1737.4 * (basis.T @ [np.sqrt(1-(i*i+j*j)/16), i/4, j/4])
            for i in range(-4, 5) for j in range(-4, 5) if i*i+j*j <= 16]
    frames, errors = [], []
    for minute in range(391):
        time = START + timedelta(minutes=minute)
        utc = time.isoformat()+"Z"
        earth, sun, pole = vectors(time)
        frames.append([*np.round(earth, 4), *np.round(sun, 3), *np.round(pole, 9),
                       *(curves[utc, k] for k in sites)])
        if minute % 10 == 0:
            errors.extend(abs(preview(p, earth, sun, pole) - area(conic(time, p))) for p in grid)
    print(f"{len(errors)} comparisons, max absolute fraction difference {max(errors):.7f}")
    if max(errors) > .001:
        raise ValueError("Shadow approximation differs by more than 0.1 percentage point")
    return {"start": START.isoformat()+"Z", "peak": int((PEAK-START).total_seconds()/60),
            "basis": np.round(basis, 10).tolist(), "stations": sites, "frames": frames}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    kernels()
    text = json.dumps(data(), separators=(",", ":"), allow_nan=False)+"\n"
    if args.check:
        if args.output.read_text() != text:
            raise ValueError("Eclipse player data changed")
    else:
        args.output.write_text(text)
