# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check the first 750 m of each azimuth against independent 2 m LROC NAC terrain."""

import argparse
import csv
import hashlib
import re
import runpy
import subprocess
from math import cos, radians
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from terrain import HERE, R, project, save

BASE = (
    "https://pds.mcp.nasa.gov/data/store/img/lunar_reconnaissance_orbiter/pds4/"
    "lroc/lro-l-lroc-5-rdr/LROLRC_2001/DATA/SDP/NAC_DTM"
)
# Product suffix, central row (zero based), first 16 KiB digest, 161-row strip digest.
NAC = {
    "S14": (
        "E034S3425",
        10322,
        "d6458cf07e04381bf40f4a39d500d0b6bbe293119b5e5ed1e68ea786d9e36f58",
        "246b8692fe559c6b61b49058ddfb9e19a5137521a9f365a00301ab0429faad1c",
    ),
    "S15": (
        "E261N0036",
        6095,
        "f30bdcb7d2c21b3a34484a8b2c3cdf77f31f057c6859eee32c3817e7d830f1b0",
        "b7dcb787521d9cdfbbc3d3d8e695f35c8a41dd78ef6e18d39dbbbd53435be989",
    ),
    "S16": (
        "E091S0155",
        5487,
        "c54ac8ba5ebfb7a9b3a04c8e1f7959a12010104bf01c3fb096293f4ddff00640",
        "69057b8a8bc98d9ae44bcbd6d3c886ad5e8e0b8ae6dc9e8f4bf174c73051aa68",
    ),
}


def read(url, start, size, path, digest):
    if path.exists():
        block = path.read_bytes()
    else:
        span = f"{start}-{start + size - 1}"
        block = subprocess.check_output(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-time",
                "90",
                "--max-filesize",
                str(size),
                "--range",
                span,
                url,
            ]
        )
    if len(block) != size or hashlib.sha256(block).hexdigest() != digest:
        raise ValueError(f"Image changed for {url}")
    if not path.exists():
        path.write_bytes(block)
    return block


def near(station, coords, cache, az):
    code, row, label_hash, strip_hash = NAC[station]
    name = "APOLLO" + station[1:]
    product = f"NAC_DTM_{name}_{code}"
    url = f"{BASE}/{name}/{product}.IMG"
    path = cache / f"nac{station[1:]}"
    label = read(url, 0, 16384, path.with_suffix(".lbl"), label_hash).decode("latin1")

    def field(key):
        return float(re.search(rf"^\s*{key}\s*=\s*([-0-9.]+)", label, re.MULTILINE)[1])

    width = int(field("RECORD_BYTES"))
    # IMAGE starts at record 2. The first file record is the embedded PDS label.
    raw = read(url, (row - 80 + 1) * width, 161 * width, path.with_suffix(".bin"), strip_hash)
    grid = np.frombuffer(raw, dtype="<f4").reshape(161, -1).astype(float)
    grid[grid < -1e20] = np.nan
    ppd = field("MAP_RESOLUTION")
    parallel = radians(field("CENTER_LATITUDE"))
    y0 = field("LINE_PROJECTION_OFFSET") - (row - 80)
    x0 = field("SAMPLE_PROJECTION_OFFSET")
    center = field("CENTER_LONGITUDE")

    def height(lat, lon):
        y = y0 - ppd * lat
        x = x0 + ppd * (lon - center) * cos(parallel)
        return map_coordinates(grid, [y, x], order=1, mode="constant", cval=np.nan)

    lat, lon = coords[:2]
    base = height(np.array([lat]), np.array([lon]))[0]
    distance = np.arange(2, 751)
    q = distance / (R * 1000)
    z = height(*project(radians(lat), radians(lon), az[:, None], q))
    if not np.all(np.isfinite(z)) or not np.isfinite(base):
        raise ValueError(f"{product} incomplete at the site")
    radius = R * 1000 + z
    angle = np.arctan2(radius * np.cos(q) - (R * 1000 + base), radius * np.sin(q))
    return product, base, np.degrees(angle.max(axis=1))


def compare(geometry, cache):
    sites = runpy.run_path(str(geometry.resolve() / "eclipse.py"))["SITES"]
    with (HERE / "crests.csv").open() as f:
        rows = list(csv.DictReader(f))
    for station in NAC:
        data = [r for r in rows if r["station"] == station]
        az = np.radians([float(r["az_deg"]) for r in data])
        regional = np.array([float(r["alt_deg"]) for r in data])
        product, base, local = near(station, sites[station], cache, az)
        yield (
            station,
            product,
            len(data),
            f"{base:.2f}",
            f"{local.max():.4f}",
            f"{min(regional - local):.4f}",
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--geometry", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    save(
        "nac.csv",
        (
            "station",
            "product",
            "azimuths",
            "site_height_m",
            "highest_local_deg",
            "min_regional_minus_local_deg",
        ),
        compare(args.geometry, args.cache),
        args.check,
    )
