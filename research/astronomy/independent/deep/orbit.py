"""Topocentric positions for comparison to archived image metadata."""

import csv
import importlib.util
from pathlib import Path

import numpy as np
from astropy.time import Time

ROOT = Path(__file__).resolve().parents[2]


def module(path):
    spec = importlib.util.spec_from_file_location(path, ROOT / path / "run.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def inputs(target):
    if target == "C023":
        orbit = module("orbit")
        rows = orbit.original(False) + orbit.decam("c023/matches.csv", "ra", "dec")
        return orbit, rows, orbit.SEED, orbit.G37
    if target != "C024":
        raise ValueError(target)
    prior = module("followup")
    with (ROOT / "followup/c024.csv").open() as f:
        rows = [(r["site"], *[float(r[k]) for k in ("mjd_utc", "ra", "dec", "sigma_arcsec")])
                for r in csv.DictReader(f)]
    with (ROOT / "followup/peaks.csv").open() as f:
        frames = {}
        for r in csv.DictReader(f):
            frames.setdefault(int(r["exposure"]), {})[int(r["east"]), int(r["north"])] = r
    rows.extend(prior.positions(frames, [497114, 497124, 554309]))
    return prior.orbit, rows, prior.SEED, []


class Track:
    def __init__(self, target):
        self.orbit, rows, seed, withheld = inputs(target)
        self.nights = {int(row[1]) for row in rows + withheld}
        residual, sigma = self.orbit.model(rows, planets=True)
        self.fit = self.orbit.fit(residual, sigma, np.ones(len(rows), dtype=bool), seed)

    def predict(self, dates, errors=False):
        # The integrator needs its reference epoch in the range of the mass ephemerides.
        dates = np.append(dates, self.orbit.EPOCH)
        t = Time(dates, format="mjd", scale="utc")
        obs = self.orbit.observer(["T09"] * len(dates), t)
        calc = self.orbit.perturbed_orbit(t.tdb.mjd - self.orbit.EPOCH, obs)

        def sky(state):
            x, y, z = calc(state)[:-1].T
            return np.rad2deg(np.column_stack((np.arctan2(y, x), np.arctan2(z, np.hypot(x, y)))))

        center = sky(self.fit.x)
        if not errors:
            return center
        scale = np.column_stack((np.cos(np.radians(center[:, 1])), np.ones(len(center)))) * 3600
        axes = self.orbit.axes(lambda x: (sky(x) - center) * scale, self.fit, slice(None))
        return np.column_stack((center, axes))
