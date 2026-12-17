# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Predict AX4 from AX6 using the other station's total eclipses."""

import csv
import itertools

import numpy as np
from scipy.ndimage import median_filter
from scipy.optimize import least_squares

from analysis import HERE, LUNAR, scale, sec, signals


def prepare(series, sky, offset):
    t, y = series["AX4"]
    u, x = series["AX6"]
    date = sky["date"]
    start, end = [sec(date, sky[a+"_utc"]) for a in ("first", "last")]
    ok = (t >= start) & (t <= end+1800)
    # Score the same timestamps for every candidate shift.
    for i, j in itertools.pairwise(u):
        if j-i > 120:
            ok &= (t < i-600) | (t > j+600)
    target = (median_filter(y, 3)[ok] - offset) / (scale(y)[0] - offset)
    x = median_filter(x, 3) / scale(x)[0]
    return t[ok], target, u, x


def estimate(data, kind, theta):
    t, y, u, x = data
    if kind == "memory":
        tau, alpha = theta
        state = np.ones_like(x)
        decay = np.exp(-np.diff(u)/tau)
        drive = (1-decay) * (x[1:]+x[:-1])/2
        for i, a in enumerate(decay):
            state[i+1] = state[i]*a + drive[i]
        pred = np.interp(t, u, x*(1-alpha*(1-state)))
    else:
        delay, power = theta
        pred = np.interp(t-delay, u, x)**power
    return (pred-y)*100


def train(data, kind):
    def residual(at):
        return np.concatenate([estimate(d, kind, at) for d in data])
    if kind == "memory":
        return least_squares(residual, [900., .3], bounds=([20., 0.], [7200., 1.])).x
    if kind == "shift":
        return [least_squares(lambda p: residual([p[0], 1.]), [150.], bounds=(-600., 600.)).x[0], 1.]
    return least_squares(residual, [150., 1.], bounds=([-600., .3], [600., 3.])).x


def compare(calibrate):
    with (LUNAR / "geometry/contacts.csv").open() as fp:
        sky = {(r["date"], r["station"][1:]): r for r in csv.DictReader(fp)}
    data = signals()
    # Estimate the electronics floor from local totalities only. The minimum
    # during the later partial eclipse includes real light.
    floors = {site: np.median([np.percentile(v["AX4"][1], 5) for (d, s), v in data.items()
                              if s == site and (d, s) in sky and d[:4] in ("1974", "1975")])
              for site in ("14", "15")}
    inputs = {k: prepare(s, sky[k], floors[k[1]] if calibrate else 0) for k, s in data.items()
              if k in sky and (k[0][:4] in ("1974", "1975") or k[0] == "1977-04-04")}
    for site, test in [("14", "15"), ("15", "14")]:
        data = [v for (d, s), v in inputs.items() if s == site and d < "1976"]
        for kind in ("shift", "shift_power", "memory"):
            theta = train(data, kind)
            for (day, target), v in inputs.items():
                if target == test:
                    errors = estimate(v, kind, theta)
                    yield [int(calibrate), site, target, day, kind, len(errors), *np.round(theta, 4),
                           round(float(np.mean(errors**2)**.5), 4)]


if __name__ == "__main__":
    with (HERE / "model.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["calibrated", "training", "site", "date", "model", "samples", "seconds", "coefficient", "rms_pp"])
        for calibrated in (False, True):
            out.writerows(compare(calibrated))
