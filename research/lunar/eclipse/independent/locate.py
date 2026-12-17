# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Estimate a stationary receiver's selenographic coordinates from eclipse center times."""

import argparse
import csv
import math
import sys
from datetime import datetime, timedelta
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq, least_squares, minimize_scalar

from shield import HERE, save

sys.path.insert(0, str(HERE.parent / "geometry"))
from eclipse import SITES, conic, contact, kernels, spice

RADIUS = 1737.4
COMMON = ("1971-08-06", "1972-01-30", "1974-06-04", "1974-11-29", "1975-05-25", "1975-11-18")


def position(lat, lon):
    return spice.latrec(RADIUS, math.radians(lon), math.radians(lat))


@lru_cache(maxsize=16384)
def center(day, lat, lon):
    site = position(lat, lon)
    return midpoint(day, site)


def midpoint(day, site):
    origin = datetime.fromisoformat(day) + timedelta(hours=12)

    def margin(s):
        return contact(conic(origin + timedelta(seconds=float(s)), site), -1)

    # Locate full coverage without the observed time or any reference station.
    best = minimize_scalar(lambda t: -margin(t), bounds=(-43200., 43200.), method="bounded",
                           options={"xatol": 0.1}).x
    if margin(best) < 0:
        raise ValueError(f"No interval of complete occultation for {day} at {site}")
    left = brentq(margin, best - 14400, best, xtol=0.0001)
    right = brentq(margin, best, best + 14400, xtol=0.0001)
    return 43200 + (left + right) / 2


def fit(data, correction):
    def residual(at):
        return np.array([center(d, *at) + correction - t for d, t in data])

    def jacobian(at):
        # A perturbation of 0.001 degree is large compared to the root tolerance.
        steps = np.eye(2) * 0.001
        return np.stack([(residual(at + h) - residual(at - h)) / .002 for h in steps], axis=1)

    result = least_squares(residual, np.zeros(2), bounds=(-89.999, 89.999), jac=jacobian,
                           xtol=1e-6, ftol=1e-9)
    if not result.success:
        raise ValueError(result.message)
    return result.x, math.sqrt(np.mean(result.fun**2))


def rows():
    with (HERE / "optical-times.csv").open() as fp:
        for r in csv.DictReader(fp):
            if r["accepted"] == "1":
                t = datetime.fromisoformat(r["mid_utc"][:-1])
                yield r["site"], r["date"], (t - datetime.fromisoformat(r["date"])).total_seconds()


def report(check):
    data = list(rows())
    coords = {site: (a, (b + 180) % 360 - 180)
              for site in ("12", "14", "15") for a, b, _, _ in [SITES["S" + site]]}
    predicted = [["date", "site", "common", "observed_s", "geometric_s", "offset_s", "corrected_error_s", "center_error_s"]]
    for site, d, t in data:
        raw = center(d, *coords[site])
        central = center(d, 0., 0.) if d in COMMON else None
        predicted.append([d, site, int(d in COMMON), t, round(raw, 2), round(t - raw, 2),
                          round(t - raw - 60, 2), "" if central is None else round(t - central - 60, 2)])
    save("optical-residuals", predicted, check)
    estimates = [["site", "correction_s", "omit", "n", "latitude", "east_longitude", "km", "rmse_s"]]
    totals = [0., 0.]
    for site, other in [("12", "15"), ("15", "12")]:
        records = [(d, t) for station, d, t in data if station == site and d in COMMON]
        if len(records) < 4:
            print(site, "insufficient coverage", len(records))
            continue
        for i, key in enumerate([site, other]):
            totals[i] += sum((center(d, *coords[key]) + 60 - t)**2 for d, t in records)
        tests = [(60, ""), (0, "")] + [(60, d) for d, _ in records]
        for adj, omit in tests:
            subset = [r for r in records if r[0] != omit]
            loc, rms = fit(subset, adj)
            distance = RADIUS * spice.vsep(position(*loc), position(*coords[site]))
            row = [site, adj, omit, len(subset), *[f"{a:.4f}" for a in loc], f"{distance:.2f}", f"{rms:.2f}"]
            estimates.append(row)
            print(*row, flush=True)
    save("optical-fit", estimates, check)
    print("Assignment squared errors (correct, swapped)", *totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    kernels()
    report(parser.parse_args().check)
