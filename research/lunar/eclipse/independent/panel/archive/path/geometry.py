"""Reproduce the two solar ephemeris requests with the Horizons API."""

import csv
import json
import sys
from math import asin, cos, dist, hypot, pi, radians, sin, sqrt, tan
from pathlib import Path
from subprocess import check_output
from urllib.parse import urlencode

SITES = (
    (14, "-17.47748,-3.64398,0", "1971-02-06 11:58", "1971-02-06 12:04"),
    (15, "3.62981,26.13407,0", "1971-08-01 17:08", "1971-08-01 17:30"),
)

FILE = Path(__file__).with_name("sun.csv")


def horizons(coords, start, end):
    query = {
        "COMMAND": "10",
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "OBSERVER",
        "CENTER": "coord@301",
        "COORD_TYPE": "GEODETIC",
        "SITE_COORD": coords,
        "START_TIME": start,
        "STOP_TIME": end,
        "STEP_SIZE": "1m",
        "QUANTITIES": "4,13",
        "CSV_FORMAT": "YES",
        "ANG_FORMAT": "DEG",
        "EXTRA_PREC": "YES",
    }
    params = urlencode({key: f"'{value}'" for key, value in query.items()})
    url = f"https://ssd.jpl.nasa.gov/api/horizons.api?format=json&{params}"
    reply = json.loads(check_output(["curl", "-LsSf", url]))
    data = reply.get("result", "")
    if "$$SOE" not in data or "$$EOE" not in data:
        raise ValueError(reply)
    for row in csv.reader(data.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()):
        yield row[0].strip(), *map(float, row[3:6])


def update():
    results = [(site, *row) for site, coords, start, end in SITES for row in horizons(coords, start, end)]
    with FILE.open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["site", "utc", "az_deg", "el_deg", "diam_arcsec"])
        out.writerows(results)


def at_site(site, start, fraction):
    with FILE.open() as fp:
        rows = [r for r in csv.DictReader(fp) if int(r["site"]) == site]
    i = next(i for i, row in enumerate(rows) if row["utc"].endswith(start))
    a, e, width = (float(rows[i][col]) for col in ("az_deg", "el_deg", "diam_arcsec"))
    da = float(rows[i + 1]["az_deg"]) - a
    de = float(rows[i + 1]["el_deg"]) - e
    az, el = a + fraction * da, e + fraction * de
    print(site, "az, el, diameter (degrees)", az, el, width / 3600)
    az, el = radians(az), radians(el)
    rate = hypot(da * cos(el), de) / 60
    for seconds in (54.34, 163):
        ratio = rate * seconds / (width / 3600)
        change = 2 / pi * (asin(ratio) + ratio * sqrt(1 - ratio * ratio))
        print(f"{seconds} s, maximum disk area change {100 * change:.3f} percentage points")
    for x in (0.68, 1):
        print(f"At {x} m east, ray passes {x / tan(az):.3f} m north and {x * tan(el) / sin(az):.3f} m up")
    for south in (0.68, 0.50):
        for yaw in (0, 5):
            angle = az + radians(yaw)
            miss = 0.68 * cos(angle) + south * sin(angle)
            print(f"Mast {south} m south, azimuth offset {yaw} degrees, cross-track miss {miss:.3f} m")
    return az


def travel(az):
    # Fig. 5-52 at 6 times the resolution used to read the 50 m scale.
    ppm = (718 - 474) * 6 / 50
    start = ((174 - 347) / ppm, (496 - 111) / ppm)
    end = (-0.34 + 1, 0.34 + 1 / tan(az))
    print("Station offset to magnetometer (east, north)", start, "distance", hypot(*start))
    for p, q in [((-0.8, 1.3), (0.8, 1.3)), ((-1, -1), (0.9, -1))]:
        length = dist(start, p) + dist(p, q) + dist(q, end)
        print(f"Route via {p}, {q}, length {length:.2f} m, mean speed {length / 72.449:.3f} m/s")


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        update()
    at_site(14, "12:00", 0)
    travel(at_site(15, "17:10", 0.75))
    at_site(15, "17:28", 0.75)
