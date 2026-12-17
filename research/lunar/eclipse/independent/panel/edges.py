# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Test half-brightness on the five previously published common eclipses."""

import csv
import gzip
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from statistics import median

import numpy as np
from scipy.ndimage import median_filter
from scipy.optimize import brentq, least_squares, minimize_scalar

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from locate import COMMON, RADIUS, SITES, center, kernels, position, rows, spice
from eclipse import area, conic

DAYS = tuple(d for d in COMMON if d != "1972-01-30")


def traces(files):
    groups = defaultdict(list)
    for path in files:
        with gzip.open(path, "rt") as fp:
            for r in csv.DictReader(fp):
                site, ch, date = r["site"], r["channel"], r["date"]
                if ch not in ("AX4", "AX5", "AX6") or (site == "12" and ch != "AX5"):
                    continue
                t = datetime.fromisoformat(r["utc"]) - datetime.fromisoformat(date)
                groups[date, site, ch].append((t.total_seconds(), int(r["count"])))
    for key, pairs in sorted(groups.items()):
        yield key, np.array(sorted(pairs)).T


def crossings(t, x):
    baseline = np.median(np.r_[x[:len(x)//4], x[-(len(x)//4):]])
    y = median_filter(x, size=3, mode="nearest") - baseline/2
    dark = np.flatnonzero(y <= 0)
    if baseline <= 10 or not len(dark):
        raise ValueError("No crossing")
    times = []
    for i in (dark[0]-1, dark[-1]):
        if i < 0 or i+1 == len(y) or t[i+1]-t[i] > 120:
            raise ValueError("Missing edge")
        times.append(t[i] - (t[i+1]-t[i])*y[i]/(y[i+1]-y[i]))
    return times


@lru_cache(maxsize=16384)
def entrance(day, lat, lon):
    origin = datetime.fromisoformat(day)
    site = position(lat, lon)

    def shape(t):
        return conic(origin + timedelta(seconds=float(t)), site)

    peak = minimize_scalar(lambda t: -shape(t)[2, 2], bounds=(0, 86400),
                           method="bounded", options={"xatol": 0.1}).x
    return brentq(lambda t: area(shape(t)) - 0.5, peak-14400, peak, xtol=0.0001)


def solve(model, values, days, bias):
    def residual(at):
        return np.array([model(d, *at) + bias - values[d] for d in days])

    def jacobian(at):
        h = np.eye(2) * 0.001
        return np.stack([(residual(at + v)-residual(at - v))/.002 for v in h], axis=1)

    ans = least_squares(residual, np.zeros(2), bounds=(-89.999, 89.999), jac=jacobian,
                        xtol=1e-6, ftol=1e-9)
    if not ans.success:
        raise RuntimeError(ans.message)
    return ans.x


def experiment():
    kernels()
    records = defaultdict(list)
    for (d, site, _), (t, x) in traces([HERE.parent / f"{n}-raw.csv.gz" for n in ("optical", "shield")]):
        if d in DAYS:
            records[site, d].append(crossings(t, x))
    measured = {k: np.median(v, axis=0) for k, v in records.items()}
    coords = {s: SITES["S"+s][:2] for s in ("12", "14", "15")}
    with (HERE.parents[1] / "geometry/contacts.csv").open() as fp:
        table = {(r["station"][1:], r["date"]): r for r in csv.DictReader(fp)}
    for (s, day), times in sorted(measured.items()):
        expected = [(datetime.fromisoformat(table[s, day][f"half_{side}_utc"][:-1])
                     - datetime.fromisoformat(day)).total_seconds() for side in ("in", "out")]
        print(s, day, "seconds relative to half coverage", np.round(times-expected, 1))
    correction = median(measured["14", d][0]-entrance(d, *coords["14"]) for d in DAYS)
    print("Apollo 14 median ingress bias", correction, flush=True)
    yield ["site", "method", "dates", "latitude", "east_longitude", "km"]
    for s in ("12", "15"):
        mid = {d: t for site, d, t in rows() if site == s}
        dark = {d: measured[s, d][0] for d in DAYS}
        for model, x, bias in [(center, mid, 60), (entrance, dark, correction)]:
            for n in (5, 3):
                distances = []
                for days in combinations(DAYS, n):
                    loc = solve(model, x, days, bias)
                    km = RADIUS * spice.vsep(position(*loc), position(*coords[s]))
                    distances.append(km)
                    yield [s, model.__name__, " ".join(days), *[f"{a:.5f}" for a in loc], f"{km:.2f}"]
                print(s, model.__name__, n, "median / worst", median(distances), max(distances), flush=True)


if __name__ == "__main__":
    with (HERE / "edges.csv").open("w") as fp:
        csv.writer(fp, lineterminator="\n").writerows(experiment())
