# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Local geometric solar occultation by the oblate Earth at Apollo PSE sites."""

import argparse
import csv
import hashlib
from datetime import datetime, timedelta
from math import cos, sin, sqrt, pi
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from scipy.optimize import brentq, minimize_scalar
import spiceypy as spice

HERE = Path(__file__).resolve().parent
BASE = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/"
KERNELS = {
    "lsk/naif0012.tls": "678e32bdb5a744117a467cd9601cd6b373f0e9bc9bbde1371d5eee39600a039b",
    "pck/pck00011.tpc": "3dff7b1dbeceaa01f25467767d3fa25816051c85d162d1edf04acb310ee28bb1",
    "spk/planets/de440s.bsp": "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2",
    "pck/moon_pa_de440_200625.bpc": "60cd55aa401ea2ea97360636f567554bfe4e37bb829f901b4460a455dfaf783f",
    "fk/satellites/moon_de440_250416.tf": "a47c71e9c9f33796bdafb2c9d69a7ee447b6016ecad80f71cd6f3e479f9cf768",
}

# LROC, Coordinates of Lunar Anthropogenic Targets (2016). ME lat, east lon, height m.
SITES = {
    "S12": (-3.0099, 336.5752, -1423, "1969-11-19"),
    "S14": (-3.64408, 342.52233, -1064, "1971-02-05"),
    "S15": (26.13411, 3.62980, -1924, "1971-07-31"),
    "S16": (-8.9759, 15.4986, 12, "1972-04-21"),
}
HEADER = ("date", "type", "station", "deployed", "first_utc", "half_in_utc", "full_in_utc",
          "peak_utc", "peak_fraction", "full_out_utc", "half_out_utc", "last_utc")


def kernels():
    for key, digest in KERNELS.items():
        local = HERE / ".raw" / Path(key).name
        if not local.exists():
            local.parent.mkdir(exist_ok=True)
            local.write_bytes(urlopen(BASE + key, timeout=100).read())
        if hashlib.sha256(local.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Kernel changed: {key}")
        spice.furnsh(str(local))


def et(utc):
    if utc.year >= 1972:
        return spice.str2et(utc.isoformat())
    # USNO tai-utc.dat, 1968 Feb through 1971 Dec. The NAIF LSK starts in 1972.
    j2000 = (utc - datetime(2000, 1, 1, 12)).total_seconds()
    mjd = 51544.5 + j2000 / 86400
    tai = j2000 + 4.2131700 + (mjd - 39126) * .002592
    return spice.unitim(tai, "TAI", "ET")


def conic(utc, site):
    epoch = et(utc)
    args = epoch, "J2000", "OBSERVER", "CN", site, "MOON", "MOON_ME_DE440_ME421"
    earth, light = spice.spkcpo("EARTH", *args)
    sun, _ = spice.spkcpo("SUN", *args)
    p = earth[:3]
    direction, distance = spice.unorm(sun[:3])
    pole = spice.pxform("J2000", "IAU_EARTH", epoch - light)[2]
    # The Earth is axisymmetric. Its spin phase and prime meridian cancel.
    a, _, b = spice.bodvrd("EARTH", "RADII", 3)[1]
    shape = np.eye(3) + ((a/b)**2 - 1)*np.outer(pole, pole)
    size = spice.bodvrd("SUN", "RADII", 3)[1][0]
    scale = size / sqrt(distance**2 - size**2)
    y = spice.ucrss(direction, p)
    x = np.cross(y, direction)
    basis = np.stack((scale*x, scale*y, direction))
    # A ray q intersects Earth when (q'Qp)^2 >= (q'Qq)(p'Qp - a^2).
    v = shape @ p
    limb = np.outer(v, v) - (p @ v - a*a)*shape
    return basis @ limb @ basis.T / (a*a)


NODES, WEIGHTS = np.polynomial.legendre.leggauss(16)
# For t=tan(theta/2), the solar rim has homogeneous coordinates R @ [1,t,t^2].
R = np.array([[1., 0., -1.], [0., 2., 0.], [1., 0., 1.]])


def area(c):
    # Split the disk into horizontal strips at every Earth/Sun limb intersection.
    v = R.T @ c @ R
    roots = np.roots([v[2, 2], 2*v[1, 2], 2*v[0, 2]+v[1, 1], 2*v[0, 1], v[0, 0]])
    t = roots.real[roots.imag == 0]
    if not len(t):
        return float(c[2, 2] > 0)
    cuts = np.sort(np.arcsin(np.sin(2*np.arctan(t))))
    edges = np.r_[-pi/2, cuts, pi/2]
    half = np.diff(edges) / 2
    angles = edges[:-1, None] + half[:, None]*(1 + NODES)
    x, y = np.cos(angles), np.sin(angles)
    # The x-axis points toward Earth. The far limb always lies past x=+1.
    b = c[0, 2] + c[0, 1]*y
    d = c[1, 1]*y*y + 2*c[1, 2]*y + c[2, 2]
    near = (-b + np.sqrt(b*b - c[0, 0]*d)) / c[0, 0]
    width = np.clip(x - near, 0, 2*x)
    return float(np.clip(half @ (x*width) @ WEIGHTS / pi, 0, 1))


def contact(c, side):
    # Max/min of the limb discriminant along the solar edge.
    def objective(angle):
        q = np.array([side*cos(angle), sin(angle), 1.])
        return -side*(q @ c @ q)
    return -side * minimize_scalar(objective, bounds=(-pi/2, pi/2), method="bounded").fun


def windows():
    with (HERE.parent / "moons.csv").open() as source:
        for row in csv.DictReader(source):
            if row["kind"]:
                maximum = datetime.fromisoformat(row["maximum"])
                origin = (maximum + timedelta(minutes=30)).replace(minute=0, second=0)
                yield maximum.date().isoformat(), origin, row["kind"]


def event(day, origin, kind, name):
    lat, lon, height, start = SITES[name]
    site = spice.latrec(1737.4 + height/1000, np.deg2rad(lon), np.deg2rad(lat))
    key = day, kind, name, int(day >= start)

    def stamp(t):
        return (origin + timedelta(seconds=round(float(t)))).isoformat()+"Z"

    def projection(t):
        return conic(origin + timedelta(seconds=float(t)), site)

    times = np.arange(-14400, 14401, 60)
    values = np.array([area(projection(t)) for t in times])
    samples = [(*key, stamp(t), f"{f:.7f}") for t, f in zip(times, values, strict=True)]
    peak = minimize_scalar(lambda t: -projection(t)[2, 2], bounds=(-7200, 7200), method="bounded").x
    if contact(projection(peak), 1) <= 0:
        return (*key, "", "", "", "", "0.0000000", "", "", ""), samples
    if contact(projection(peak), -1) <= 0:
        peak = minimize_scalar(lambda t: -area(projection(t)), bounds=(peak-600, peak+600),
                               method="bounded").x
    maximum = area(projection(peak))

    def bounds(test):
        if test(projection(peak)) <= 0:
            return "", ""
        def root(t):
            return test(projection(t))
        return stamp(brentq(root, -14400, peak)), stamp(brentq(root, peak, 14400))

    first, last = bounds(lambda c: contact(c, 1))
    half_in, half_out = bounds(lambda c: area(c) - .5)
    full_in, full_out = bounds(lambda c: contact(c, -1))
    return (*key, first, half_in, full_in, stamp(peak), f"{maximum:.7f}", full_out, half_out, last), samples


def save(name, header, rows, check):
    path = HERE / (name+".csv")
    if check:
        with path.open() as stream:
            if list(csv.reader(stream)) != [list(header), *[list(map(str, r)) for r in rows]]:
                raise ValueError(f"{name} changed")
        return
    with path.open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    kernels()
    rows, curves = [], []
    for day, origin, kind in windows():
        for name in SITES:
            summary, samples = event(day, origin, kind, name)
            rows.append(summary)
            curves.extend(samples)
    save("contacts", HEADER, rows, args.check)
    save("curves", (*HEADER[:4], "utc", "fraction"), curves, args.check)
