# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check the eclipse exit clock under two conventions for tied low readings."""

import csv
import gzip
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.ndimage import median_filter
from scipy.optimize import minimize_scalar
from scipy.signal import lfilter

HERE = Path(__file__).resolve().parent
GEOMETRY = HERE.parents[1] / "geometry"


def minutes(utc, end):
    return (datetime.fromisoformat(utc.removesuffix("Z")) - end).total_seconds() / 60


def records():
    ends = {}
    with (GEOMETRY / "contacts.csv").open() as fp:
        for r in csv.DictReader(fp):
            if r["full_out_utc"]:
                ends[r["date"], r["station"][1:]] = datetime.fromisoformat(r["full_out_utc"][:-1])
    curves = defaultdict(list)
    with (GEOMETRY / "curves.csv").open() as fp:
        for r in csv.DictReader(fp):
            k = r["date"], r["station"][1:]
            if k in ends:
                curves[k].append((minutes(r["utc"], ends[k]), float(r["fraction"])))
    readings = defaultdict(list)
    with gzip.open(HERE.parent / "shield-raw.csv.gz", "rt") as fp:
        for r in csv.DictReader(fp):
            k = r["date"], r["site"]
            if k in ends and r["channel"] in ("AT1", "AT2"):
                readings[*k, r["channel"]].append((minutes(r["utc"], ends[k]), int(r["count"])))
    return ends, curves, readings


def lag(series, first):
    t, x = np.array(series).T
    y = median_filter(x, size=9)
    ties = t[y == y.min()]
    return ties[0] if first else (ties[0] + ties[-1])/2


def model(curve, tau):
    t, x = np.array(curve).T
    if not np.allclose(np.diff(t), 1):
        raise ValueError("Expected one-minute steps")
    # Integrate dy/dt = (x-y)/tau exactly between successive linear samples.
    a = np.exp(-1/tau)
    c = tau * (1-a)
    y = lfilter([1-c, c-a], [1, -a], x, zi=[c*x[0]])[0]
    i = np.flatnonzero((x[:-1] >= y[:-1]) & (x[1:] < y[1:]) & (np.diff(x) < 0))[0]
    return t[i] + tau*np.log1p((x[i]-y[i])/tau/(x[i]-x[i+1]))


def rms(x):
    return round(float(np.sqrt(np.mean(x*x))), 4)


def check():
    ends, curves, readings = records()
    dates = sorted({d for d, _, _ in readings})
    gaps = np.array([(ends[d, "16"]-ends[d, "14"]).total_seconds()/60 for d in dates])

    def predict(s, tau):
        return np.array([model(curves[d, s], tau) for d in dates])

    for first in (True, False):
        seen = {(s, c): np.array([lag(readings[d, s, c], first) for d in dates])
                for s in ("14", "16") for c in ("AT1", "AT2")}
        training = seen["14", "AT1"]
        diff = seen["16", "AT1"] - training
        observed = gaps + diff
        fit = minimize_scalar(lambda t: np.mean((predict("14", t)-training)**2),
                              bounds=(1, 300), method="bounded")
        print("first" if first else "center", "time constant in minutes", round(fit.x, 2))
        for key, y in seen.items():
            print(*key, "minutes after exit", y.round(2), "model RMS", rms(y-predict(key[0], fit.x)))
        print("gap RMS geometry, leave-one-out mean, model",
              rms(diff), rms((observed-observed.mean()) * len(dates)/(len(dates)-1)),
              rms(diff-predict("16", fit.x)+predict("14", fit.x)))


if __name__ == "__main__":
    check()
