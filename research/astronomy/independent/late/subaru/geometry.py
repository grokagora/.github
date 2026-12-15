"""Bracket each metadata field in east and north with public CADC offset lookups."""

import argparse
import csv
import importlib.util
import io
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("screen", HERE / "screen.py")
screen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(screen)
# Pairs of adjacent sampled offsets that straddle a change in indexed membership.
EAST = [-70, -68, -8, -7, -6, 22, 24, 84, 86]
NORTH = [-92, -90, -56, -54, -18, -17, 1, 2, 36, 38, 74, 76]


def probes(rows, center, scale):
    offsets = [(e, 0) for e in EAST] + [(0, n) for n in NORTH]
    positions = [[f"{v:.9f}" for v in center + offset / scale] for offset in offsets]
    with ThreadPoolExecutor(max_workers=2) as pool:
        for offset, xy, fields in zip(offsets, positions, pool.map(screen.query, positions), strict=True):
            yield [*offset, *xy, *(int(r["image"] in fields) for r in rows)]


def bounds(samples, i, axis):
    offsets = [(int(r[axis]), int(r[i+4])) for r in samples if int(r[axis])]
    inside = [value for value, hit in offsets if hit]
    lower = max(value for value, hit in offsets if not hit and value < min(inside))
    upper = min(value for value, hit in offsets if not hit and value > max(inside))
    return (lower + max(inside))/2, (upper + min(inside))/2


def run(live):
    with (HERE / "fields.csv").open() as f:
        rows = list(csv.DictReader(f))
    positions = np.array([[r["ra_deg"], r["dec_deg"]] for r in rows], float)
    center = positions.mean(axis=0)
    scale = 60 * np.array([np.cos(np.radians(center[1])), 1.0])
    path = HERE / "samples.csv"
    header = ["east_arcmin", "north_arcmin", "ra_deg", "dec_deg", *(r["image"] for r in rows)]
    if live:
        samples = list(probes(rows, center, scale))
        with path.open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(samples)
    with path.open() as f:
        stored, *samples = csv.reader(f)
    if stored != header:
        raise ValueError("Unexpected image order")
    output = io.StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow("image field center_e_min center_e_max center_n_min center_n_max radius_min radius_max".split())
    for i, row in enumerate(rows):
        east, north = (bounds(samples, i, axis) for axis in (0, 1))
        offset = (positions[i] - center) * scale
        corners = np.array(list(product(east, north)))
        closest = np.clip(offset, corners.min(axis=0), corners.max(axis=0))
        radii = [np.linalg.norm(closest-offset), max(np.linalg.norm(corners-offset, axis=1))]
        table.writerow([row["image"], row["field"], *east, *north, *(f"{v:.3f}" for v in radii)])
    target = HERE / "geometry.csv"
    if live:
        target.write_text(output.getvalue())
    elif target.read_text() != output.getvalue():
        raise ValueError("Geometry changed")
    print("Verified", len(samples), "offsets and", len(rows), "candidate pointings")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", action="store_true", help="repeat the public CADC metadata queries")
    run(parser.parse_args().archive)
