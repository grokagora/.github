"""Fit the twelve existing measurements without using any withheld object positions."""

import csv
import importlib.util
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "followup"
spec = importlib.util.spec_from_file_location("followup", BASE / "run.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
orbit = prior.orbit


def training():
    with (BASE / "c024.csv").open() as f:
        rows = [(r["site"], float(r["mjd_utc"]), float(r["ra"]), float(r["dec"]),
                 float(r["sigma_arcsec"])) for r in csv.DictReader(f)]
    frames = {}
    with (BASE / "peaks.csv").open() as f:
        for r in csv.DictReader(f):
            if r["east"] == r["north"] == "0":
                frames[int(r["exposure"])] = {(0, 0): r}
    return rows + prior.positions(frames, [497114, 497124, 554309])


def predict(mjd, errors=False):
    rows = training() + [("W84", t, 0, 0, np.nan) for t in mjd]
    residual, sigma = orbit.model(rows, planets=True)
    mask = np.isfinite(sigma)
    fit = orbit.fit(residual, sigma, mask, prior.SEED)
    pos = residual(fit.x)[~mask] / 3600
    if not errors:
        return pos
    # Propagate the covariance on each observation's local tangent plane.
    covariance = np.linalg.inv(fit.jac.T @ fit.jac)
    columns = []
    for step in np.diag(fit.x * 1e-5):
        diff = residual(fit.x + step) - residual(fit.x - step)
        columns.append(diff[~mask] / (2 * step.sum()))
    jac = np.stack(columns, axis=-1)
    jac[:, 0] *= np.cos(np.radians(pos[:, 1, None]))
    axes = np.sqrt(np.linalg.eigvalsh(jac @ covariance @ jac.transpose(0, 2, 1)))
    return pos, axes
