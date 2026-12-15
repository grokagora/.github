"""Fix the C024 forecast using the previously measured positions only."""

import argparse
import csv
import importlib.util
import io
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def load(path):
    spec = importlib.util.spec_from_file_location(path, HERE.parent / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def solution():
    fit = load("crosscheck/run.py")
    rows = fit.measurements()
    # Use CFHT's own station code for the two nightly means at Maunakea.
    fit.orbit.SITES["T14"] = (204.53109, 0.941717, 0.337240)
    for i in (12, 13):
        rows[i] = ("T14", *rows[i][1:])
    residual, sigma = fit.orbit.model(rows, planets=True)
    state = fit.orbit.fit(residual, sigma, np.isfinite(sigma), fit.track.prior.SEED)
    return fit.orbit, rows, state


def selected():
    with (HERE.parent / "c024/primary.csv").open() as f:
        used = {r["utc_mid"][:10] for r in csv.DictReader(f)}
    with (HERE.parent / "c024/coverage.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["status"] == "inside" and r["utc_mid"][:10] not in used]
    if len(rows) != 27 or len({r["utc_mid"][:10] for r in rows}) != 17:
        raise ValueError("Unexpected archive selection")
    return rows


def predictions():
    rows = selected()
    times = [float(r["mjd_mid"]) for r in rows]
    model = load("trajectory.py")
    sky, cov = model.predict(solution(), ["W84"] * len(times), times, True)
    out = io.StringIO()
    table = csv.writer(out, lineterminator="\n")
    keys = "expnum archive_file seconds band utc_mid mjd_mid".split()
    tail = "hdu_idx ccdnum detector fwhm_px edge_arcsec".split()
    table.writerow([*keys, "ra_deg", "dec_deg", "minor_arcsec", "major_arcsec",
                    "axis_east", "axis_north", *tail])
    for r, xy, matrix in zip(rows, sky, cov, strict=True):
        values, axes = np.linalg.eigh(matrix)
        unit = axes[:, 1] * np.sign(axes[0, 1])
        table.writerow([*(r[k] for k in keys), *(f"{v:.9f}" for v in xy),
                        *(f"{v:.6f}" for v in [*np.sqrt(values), *unit]), *(r[k] for k in tail)])
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = predictions()
    if args.check:
        if data != (HERE / "predictions.csv").read_text():
            raise SystemExit("Forecast changed")
    else:
        print(data, end="")
