# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Cross-check the horizon list with a Moon-centered ephemeris and hourly brackets."""

import argparse
import csv
import runpy
from collections import Counter
from itertools import pairwise
from math import asin, cos, degrees, radians, sin, sqrt
from pathlib import Path

import spiceypy as spice
from scipy.optimize import bisect

HERE = Path(__file__).resolve().parent
FRAME = "MOON_ME_DE440_ME421"


def direction(et):
    sun, _ = spice.spkpos("SUN", et, "J2000", "CN", "MOON")
    return spice.mxv(spice.pxform("J2000", FRAME, et), sun)


def radial(coords):
    lat, lon, alt, _ = coords
    a, b = radians(lat), radians(lon)
    return (cos(a) * cos(b), cos(a) * sin(b), sin(a)), 1737.4 + alt / 1000


def check(geometry):
    eclipse = runpy.run_path(str(geometry / "eclipse.py"))
    for source in eclipse["KERNELS"]:
        assert (geometry / ".raw" / Path(source).name).is_file()
    eclipse["kernels"]()
    with (HERE / "horizon.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 277 and {r["station"] for r in rows} == {"S14", "S15", "S16"}
    assert all(a["utc"] < b["utc"] for a, b in pairwise(rows))
    start = spice.str2et("1974 JAN 1 00:00:00 UTC")
    stop = spice.str2et("1977 OCT 1 00:00:00 UTC")
    times = [start + i * 3600 for i in range(int((stop - start) / 3600) + 1)]
    if times[-1] < stop:
        times.append(stop)
    positions = [direction(t) for t in times]
    radius = spice.bodvrd("SUN", "RADII", 3)[1][0]
    for station in ("S14", "S15", "S16"):
        up, height = radial(eclipse["SITES"][station])

        def projected(pos, up=up, height=height):
            return sum(a * b for a, b in zip(up, pos)) - height

        samples = [projected(x) for x in positions]
        roots = [
            bisect(lambda t: projected(direction(t)), times[i], times[i + 1], xtol=0.0001)
            for i, (a, b) in enumerate(pairwise(samples))
            if a * b < 0
        ]
        events = [r for r in rows if r["station"] == station]
        assert len(roots) == len(events)
        assert all(a["event"] != b["event"] for a, b in pairwise(events))
        err = []
        slopes = []
        limb = []
        for t, r in zip(roots, events, strict=True):
            utc = spice.str2et(r["utc"].removesuffix("Z"))
            rate = float(r["slope_deg_h"])
            before, after = projected(direction(utc - 1)), projected(direction(utc + 1))
            sign = 1 if r["event"] == "sunrise" else -1
            assert sign * before < 0 < sign * after and sign * rate > 0
            err.append(abs(utc - t))
            dist = sqrt(sum((x - height * u) ** 2 for x, u in zip(direction(t), up)))
            slope = degrees(asin((after - before) / (2 * dist))) * 3600
            assert abs(slope - rate) < 1e-5
            slopes.append(abs(rate))
            limb.append(60 * degrees(asin(radius / dist)) / abs(rate))
        assert max(err) <= 0.501
        cadence = [(b - a) / 86400 for a, b in zip(roots, roots[2:])]
        assert min(cadence) > 29 and max(cadence) < 30
        print(
            station,
            dict(Counter(r["event"] for r in events)),
            f"max rounding discrepancy {max(err):.6f} s",
            f"same-direction interval {min(cadence):.4f} to {max(cadence):.4f} d",
            f"absolute slope {min(slopes):.6f} to {max(slopes):.6f} deg/h",
            f"estimated limb time {min(limb):.2f} to {max(limb):.2f} min",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, default=HERE)
    check(parser.parse_args().geometry.resolve())
