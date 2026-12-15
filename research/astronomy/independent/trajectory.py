"""Predict positions from the two fixed orbit extensions without using test data."""

import csv
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    spec = importlib.util.spec_from_file_location(path, ROOT / path / "run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def training(name):
    if name == "C023":
        orbit = load("orbit")
        extra = orbit.decam("c023/matches.csv", "ra", "dec")
        return orbit, orbit.original(False) + extra, orbit.SEED
    if name != "C024":
        raise ValueError(name)
    study = load("followup")
    with (ROOT / "followup/c024.csv").open() as stream:
        rows = [(r["site"], float(r["mjd_utc"]), float(r["ra"]), float(r["dec"]),
                 float(r["sigma_arcsec"])) for r in csv.DictReader(stream)]
    with (ROOT / "followup/peaks.csv").open() as stream:
        for r in csv.DictReader(stream):
            if r["exposure"] in {"497114", "497124", "554309"} and r["east"] == r["north"] == "0":
                rows.append(("W84", float(r["mjd"]), float(r["ra"]), float(r["dec"]), 0.2))
    if len(rows) != 12:
        raise ValueError("Incomplete C024 training data")
    return study.orbit, rows, study.SEED


def solve(name):
    orbit, rows, seed = training(name)
    orbit.SITES.update({"F51": (203.74409, 0.936241, 0.351543), "500": (0, 0, 0)})
    residual, sigma = orbit.model(rows, planets=True)
    fit = orbit.fit(residual, sigma, np.isfinite(sigma), seed)
    return orbit, rows, fit


def predict(solution, sites, dates, errors=False):
    orbit, rows, fit = solution
    targets = [(site, mjd, 0, 0, np.nan) for site, mjd in zip(sites, dates, strict=True)]
    residual, sigma = orbit.model(rows + targets, planets=True)
    sky = residual(fit.x)[len(rows):] / 3600
    if not errors:
        return sky
    centered = [(*row[:2], ra, dec, np.nan) for row, (ra, dec) in zip(targets, sky, strict=True)]
    delta, _ = orbit.model(rows + centered, planets=True)
    covariance = np.linalg.inv(fit.jac.T @ fit.jac)
    columns = []
    for step in np.diag(fit.x * 1e-5):
        diff = delta(fit.x + step) - delta(fit.x - step)
        columns.append(diff[len(rows):] / (2 * step.sum()))
    jac = np.stack(columns, axis=-1)
    return sky, jac @ covariance @ jac.transpose(0, 2, 1)
