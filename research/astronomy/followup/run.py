"""Recheck the C024 motion and the fixed-source alternative for C224."""

import argparse
import csv
import importlib.util
import io
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("orbit", HERE.parent / "orbit/run.py")
orbit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(orbit)
orbit.EPOCH = 58432.17376429953
SEED = np.array([27.24444642, 24.48302997, 7.87016501, -0.00253829, 0.00206025, 0.00077578])


def positions(frames, numbers):
    return [("W84", *[float(frames[i][0, 0][k]) for k in ("mjd", "ra", "dec")], 0.2)
            for i in numbers]


def controls(frames, science, reference):
    common = set.intersection(*(set(frames[i]) for i in science + reference))
    common.remove((0, 0))

    def faintest(point):
        return min(float(frames[i][point]["peak"]) for i in science)

    def repeats(point):
        return max(float(frames[i][point]["peak"]) for i in reference) >= 4

    threshold = faintest((0, 0))
    bright = [p for p in common if faintest(p) >= threshold]
    survivors = sum(not repeats(p) for p in bright)
    print(science, "repeats", repeats((0, 0)), "shifted windows", len(common),
          "as bright", len(bright), "after rejecting repeats", survivors)


def motion(points):
    (_, _, ra, dec, _), (_, _, ra2, dec2, _) = points
    return 3600 * np.array([(ra2 - ra) * np.cos(np.radians(dec)), dec2 - dec])


def analyze():
    with (HERE / "c024.csv").open() as f:
        base = [(r["site"], float(r["mjd_utc"]), float(r["ra"]), float(r["dec"]),
                 float(r["sigma_arcsec"])) for r in csv.DictReader(f)]
    frames = {}
    with (HERE / "peaks.csv").open() as f:
        for r in csv.DictReader(f):
            frames.setdefault(int(r["exposure"]), {})[int(r["east"]), int(r["north"])] = r

    controls(frames, [497114, 497124], [768872, 768873])
    controls(frames, [554309], [783868, 790950])
    controls(frames, [392838, 392841], [510908, 510909])
    for group in ([392838, 510908], [392841, 510909]):
        print(group, "same-band shift", np.linalg.norm(motion(positions(frames, group))))

    extra = positions(frames, [497114, 497124, 554309])
    rows = base + extra
    residual, sigma = orbit.model(rows, planets=True)
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    table.writerow(["fit", "original_rms", "first_2015", "second_2015", "july_2016"])
    for label, use in [("release", [False, False, False]), ("add_2016", [False, False, True]),
                       ("add_2015", [True, True, False]), ("all", [True, True, True])]:
        mask = np.array([True] * len(base) + use)
        result = orbit.fit(residual, sigma, mask, SEED)
        error = residual(result.x)
        rms = np.sqrt(np.mean(np.sum(error[:-3]**2, axis=1)))
        distances = np.linalg.norm(error[-3:], axis=1)
        table.writerow([label, *[f"{v:.4f}" for v in (rms, *distances)]])
        if label == "add_2016":
            measured = motion(extra[:2])
            predicted = measured + error[-2] - error[-3]
            print("Measured and predicted 2015 displacement", measured, predicted)
            print("Formal prediction axes", orbit.axes(residual, result, ~mask))
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true", help="verify the stored residuals (default)")
    args = parser.parse_args()
    table = analyze()
    path = HERE / "residuals.csv"
    if args.write:
        path.write_text(table, newline="")
    elif path.read_text() != table:
        raise SystemExit("Fit mismatch")
    print(table)
