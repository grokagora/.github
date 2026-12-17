# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""July 1975 dawn sections in meters from the station tangent plane."""

import argparse
import csv
import json
import runpy
from math import radians
from pathlib import Path

import numpy as np
import sldem
from scipy.ndimage import map_coordinates
from terrain import HERE, R, project


def section(row, site, cache):
    lat, lon = map(radians, site[:2])
    grid, top, west = sldem.read(row["station"], cache)
    az = radians(float(row["crest_az_deg"]))
    distance = float(row["range_km"])
    ranges = np.r_[0.0, np.arange(0.06, 1.30 * distance + 0.015, 0.015)]
    arc = ranges / R
    phi, lam = project(lat, lon, az, arc)
    ix = [(top - phi) * sldem.PPD - 0.5, (lam - west) * sldem.PPD - 0.5]
    radius = R + map_coordinates(grid, ix, output=np.float64, order=1, mode="constant", cval=np.nan)
    x = 1000 * radius * np.sin(arc)
    y = 1000 * (radius * np.cos(arc) - radius[0])
    crest = 1 + np.argmax(np.arctan2(y[1:], x[1:]))
    if abs(ranges[crest] - distance) > 0.0001 or not np.isfinite(y).all():
        raise ValueError(f"Incorrect crest for {row['station']}")
    # Keep both the highest angular obstruction and highest terrain point.
    stride = np.linspace(0, len(x) - 1, min(len(x), 420)).round().astype(int)
    keep = np.unique(np.r_[stride, crest, np.argmax(y)])
    profile = np.round(np.column_stack((x, y))[keep], 3).tolist()
    fields = ("range_km", "crest_alt_deg", "crest_az_deg", "sun_radius_deg", "sun_alt_deg")
    return {
        "profile": profile,
        "crest_x_m": round(float(x[crest]), 3),
        "crest_y_m": round(float(y[crest]), 3),
        "first_light_utc": row["first_light_utc"],
        "radial_utc": row["radial_utc"],
        **{key: float(row[key]) for key in fields},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    sites = runpy.run_path(str(args.geometry.resolve() / "eclipse.py"))["SITES"]
    sections = {}
    with (HERE / "terrain.csv").open() as f:
        for record in csv.DictReader(f):
            name = record["station"]
            if record["radial_utc"].startswith("1975-07-") and name[1:] not in sections:
                sections[name[1:]] = section(record, sites[name], args.cache)
    if set(sections) != {"14", "15", "16"}:
        raise ValueError("Missing dawn")
    text = json.dumps(sections, separators=(",", ":"), allow_nan=False) + "\n"
    path = HERE / "sections.json"
    if args.check:
        if path.read_text() != text:
            raise ValueError("Sections changed")
    else:
        path.write_text(text)
