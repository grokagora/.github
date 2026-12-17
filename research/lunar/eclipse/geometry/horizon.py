# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Solar center crossings of a radial horizon at the Apollo 14–16 seismometers."""

import argparse
import csv
import io
import runpy
from math import asin, degrees, radians
from pathlib import Path

import spiceypy as spice
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
FRAME = "MOON_ME_DE440_ME421"
START = "1974-01-01T00:00:00"
STOP = "1977-10-01T00:00:00"
STATIONS = ("S14", "S15", "S16")


def site_position(coordinates):
    lat, lon, height, _ = coordinates
    return spice.latrec(1737.4 + height/1000, radians(lon), radians(lat))


def crossings(site):
    up = spice.vhat(site)

    def altitude(et):
        state, _ = spice.spkcpo("SUN", et, FRAME, "OBSERVER", "CN", site, "MOON", FRAME)
        return degrees(asin(spice.vdot(up, spice.vhat(state[:3]))))

    left, end = spice.str2et(START), spice.str2et(STOP)
    a = altitude(left)
    while left < end:
        right = min(left + 6*3600, end)
        b = altitude(right)
        if a == 0 or a*b < 0:
            t = brentq(altitude, left, right, xtol=0.0001)
            rate = (altitude(t+60) - altitude(t-60)) * 30
            yield t, "sunrise" if rate > 0 else "sunset", rate
        left, a = right, b


def predict(geometry):
    model = runpy.run_path(str(geometry / "eclipse.py"))
    for source in model["KERNELS"]:
        path = geometry / ".raw" / Path(source).name
        if not path.is_file():
            raise FileNotFoundError(path)
    model["kernels"]()
    for station in STATIONS:
        site = site_position(model["SITES"][station])
        for et, event, rate in crossings(site):
            yield spice.et2utc(et, "ISOC", 0) + "Z", station, event, f"{rate:.6f}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, default=HERE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(("utc", "station", "event", "slope_deg_h"))
    writer.writerows(sorted(predict(args.geometry.resolve())))
    out = HERE / "horizon.csv"
    if args.check:
        if out.read_bytes() != buf.getvalue().encode():
            raise ValueError("Horizon predictions changed")
    else:
        out.write_text(buf.getvalue())
