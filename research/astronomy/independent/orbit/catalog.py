"""Compare published astrometry against the q >= 10 au JPL SBDB sample."""

import csv
import gzip
import json
from pathlib import Path
import sys

import numpy as np
from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
from astropy.time import Time
import astropy.units as u

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import trajectory

RAW = HERE / ".raw"
EPS = np.deg2rad(84381.448 / 3600)
CONTROL = [("F51", 56994 + t, 15 * (4 + 57 / 60 + r / 3600), 38 + 53 / 60 + d / 3600, 0.1)
           for t, r, d in [(0.395926, 29.518, 14.67), (0.407456, 29.466, 14.50),
                           (0.430683, 29.374, 14.48)]]


def elements(table):
    jd, e, a, inc, node, arg, anomaly, motion, tp = (
        np.array([r[f] for r in table], dtype=float)
        for f in "epoch e a i om w ma n tp".split())
    anomaly = np.where(np.isnan(anomaly), (jd - tp) * motion, anomaly)
    if not np.all(np.isfinite([jd, e, a, inc, node, arg, anomaly, motion])):
        raise ValueError("Incomplete elements")
    inc, node, arg, anomaly, motion = np.deg2rad([inc, node, arg, anomaly, motion])
    x = np.array([np.cos(node), np.sin(node), np.zeros_like(node)])
    y = np.array([-np.sin(node) * np.cos(inc), np.cos(node) * np.cos(inc), np.sin(inc)])
    eq = np.array([[1., 0, 0], [0, np.cos(EPS), -np.sin(EPS)], [0, np.sin(EPS), np.cos(EPS)]])
    p = eq @ (x * np.cos(arg) + y * np.sin(arg)) * a
    q = eq @ (y * np.cos(arg) - x * np.sin(arg)) * (a * np.sqrt(1 - e**2))

    def orbit(t):
        m = (anomaly + motion * (t - jd) + np.pi) % (2 * np.pi) - np.pi
        low, high = m - e, m + e
        for _ in range(54):
            E = (low + high) / 2
            left = E - e * np.sin(E) < m
            low, high = np.where(left, E, low), np.where(left, high, E)
        r = (np.cos(E) - e) * p + np.sin(E) * q
        v = (np.cos(E) * q - np.sin(E) * p) * motion / (1 - e * np.cos(E))
        return np.vstack([r, v]).T

    return jd, orbit


def separation(rows, vectors):
    ra, dec = np.deg2rad([[r[2], r[3]] for r in rows]).T
    unit = np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
    chord = np.linalg.norm(vectors / np.linalg.norm(vectors, axis=-1, keepdims=True) - unit, axis=-1)
    return 7200 * np.rad2deg(np.arcsin(np.clip(chord / 2, 0, 1)))


def screen(kepler, row):
    t = Time(row[1], format="mjd", scale="utc")
    earth = (get_body_barycentric("earth", t) - get_body_barycentric("sun", t)).xyz.to_value(u.au)
    vec = kepler(t.tdb.jd)[:, :3] - earth
    return separation([row], vec) / 3600


def refine(orbit, epoch, state, rows, offsets=0):
    orbit.EPOCH = epoch - 2400000.5
    times = Time([r[1] for r in rows], format="mjd", scale="utc")
    obs = orbit.observer([r[0] for r in rows], times) + offsets
    # Anchor the interpolated planetary trajectories at the catalog epoch too.
    dt = np.r_[times.tdb.mjd - orbit.EPOCH, -1, 0]
    integrate = orbit.perturbed_orbit(dt, np.vstack([obs, np.zeros((2, 3))]))
    return separation(rows, integrate(state)[:-2])


def main():
    s = json.loads(gzip.decompress((HERE / "sbdb.json.gz").read_bytes()))
    table = [dict(zip(s["fields"], r, strict=True)) for r in s["data"]]
    if len(table) != int(s["count"]) or any(float(r["q"]) < 10 or float(r["e"]) >= 1 for r in table):
        raise ValueError("Invalid JPL query")
    jd, kepler = elements(table)
    states = kepler(jd)
    orbit = trajectory.load("orbit")
    orbit.SITES["F51"] = (203.74409, 0.936241, 0.351543)
    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow(["target", "designation", "arc_days", "code", "first_deg", "last_deg",
                     "refined_first_arcsec", "refined_last_arcsec", "min_arcsec", "median_arcsec"])
    with solar_system_ephemeris.set(str(RAW / "de440s.bsp")):
        for name, rows in (("C023", trajectory.training("C023")[1][:14]),
                           ("C024", trajectory.training("C024")[1][:9]), ("WD81", CONTROL)):
            first = screen(kepler, rows[0])
            last = screen(kepler, rows[-1])
            keep = np.flatnonzero(np.minimum(first, last) <= 2)
            result = []
            for i in keep:
                item = table[i]
                sep = refine(orbit, jd[i], states[i], rows)
                result.append([name, item["pdes"], item["data_arc"], item["condition_code"],
                               first[i], last[i], sep[0], sep[-1], sep.min(), np.median(sep)])
            for row in sorted(result, key=lambda x: x[-1]):
                report.writerow([*row[:4], *(f"{v:.5f}" for v in row[4:])])
            sys.stdout.flush()


if __name__ == "__main__":
    main()
