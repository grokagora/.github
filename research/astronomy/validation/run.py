"""Reproduce the C023 footprint and alternate-position checks."""

import argparse
import csv
import importlib.util
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parent
VIEWER = "https://www.legacysurvey.org/viewer/"
BOUNDS = "ralo=38.35&rahi=39.95&declo=16.05&dechi=17.05&layer=ls-dr10"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def predict(orbit, rows):
    initial = orbit.original(False) + orbit.decam("c023/matches.csv", "ra", "dec")[1:]
    # At zero reference angles, the orbit residual returns absolute angles in arcseconds.
    targets = [("W84", float(row["mjd_mid"]), 0, 0, np.nan) for row in rows]
    error, sigma = orbit.model(initial + targets, planets=True)
    mask = np.isfinite(sigma)
    fit = orbit.fit(error, sigma, mask, orbit.SEED)
    return error(fit.x)[~mask] / 3600


def edge(ra, dec, corners):
    points = (np.array(corners) - [ra, dec]) * [3600 * np.cos(np.deg2rad(dec)), 3600]
    lines = np.roll(points, -1, axis=0) - points
    side = points[:, 0] * lines[:, 1] - points[:, 1] * lines[:, 0]
    t = np.clip(-np.sum(points * lines, axis=1) / np.sum(lines**2, axis=1), 0, 1)
    distance = np.linalg.norm(points + t[:, None] * lines, axis=1).min()
    return -distance if np.all(side > 0) or np.all(side < 0) else distance


def footprints(rows, predictions):
    with urlopen(f"{VIEWER}ccds/?{BOUNDS}", timeout=60) as response:
        polygons = json.load(response)["polys"]
    for row, (ra, dec) in zip(rows, predictions, strict=True):
        prefix = "decam " + row["expnum"] + "-"
        distance, ccd = min((edge(ra, dec, p["radecs"]), p["name"].split("-")[1])
                            for p in polygons if p["name"].startswith(prefix))
        with urlopen(f"{VIEWER}ccd/ls-dr10/decam-{row['expnum']}-{ccd}", timeout=30) as reply:
            if row["exposure"] not in reply.read().decode():
                raise ValueError(f"Exposure ID mismatch for {row['exposure']}")
        yield [row["exposure"], f"{ra:.8f}", f"{dec:.8f}", ccd, f"{distance:.2f}"]


def table(name, header, rows, check):
    path = ROOT / name
    if check:
        with path.open(newline="") as stream:
            expected = list(csv.reader(stream))
        if expected[0] != header.split():
            raise SystemExit(f"Columns differ in {name}")
        for old, new in zip(expected[1:], rows, strict=True):
            if name == "coverage.csv":
                if old[0] != new[0] or old[3:] != new[3:]:
                    raise SystemExit(f"Detector boundary changed for {new[0]}")
                old, new = old[1:3], new[1:3]
                tolerance = 1e-7
            else:
                tolerance = 1e-4
            np.testing.assert_allclose(np.array(old, float), np.array(new, float),
                                       atol=tolerance, rtol=0)
        print(f"Verified {name}")
    else:
        with path.open("w", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(header.split())
            writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare saved results without writing")
    parser.add_argument("--live", action="store_true", help="fetch Legacy Survey CCD boundaries")
    args = parser.parse_args()
    orbit = load("orbit", "../orbit/run.py")
    with (ROOT / "frames.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    positions = predict(orbit, rows)
    if args.live:
        coverage = list(footprints(rows, positions))
        table("coverage.csv", "exposure ra_deg dec_deg ccd outside_arcsec", coverage, args.check)
    else:
        with (ROOT / "coverage.csv").open(newline="") as stream:
            coverage = list(csv.reader(stream))[1:]
        registered = [[float(r[1]), float(r[2])] for r in coverage]
        np.testing.assert_allclose(registered, positions, rtol=0, atol=1e-7)
        print("Verified predicted positions. Use --live to verify footprints.")
    for row, (name, _, _, ccd, gap) in zip(rows, coverage, strict=True):
        if row["exposure"] != name or (float(gap) < 0) != (row["status"] == "known"):
            raise ValueError(f"Unexpected detector coverage for {name}")
        print(name, ccd, gap)

    compare = load("displacement", "displacement.py").compare
    tests = []
    for error, shared in ((0.30, 0), (0.15, 0), (0.60, 0), (0.30, 0.10)):
        results = compare(orbit, error, shared)
        tests.append([f"{r:.6f}" if i != 3 else str(r) for i, r in enumerate(results)])
    table("alternatives.csv", "g37_sigma shared_sigma score as_close best_grid max_linear_error "
          "best_continuous east_shift north_shift minor_axis major_axis "
          "refit_score refit_grid refit_continuous", tests, args.check)


if __name__ == "__main__":
    main()
