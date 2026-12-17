# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Cross-check the optical fits by searching the near side with tangent planes."""

import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import spiceypy as spice
from scipy.interpolate import CubicSpline, RectBivariateSpline
from scipy.optimize import minimize

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "geometry"))
from eclipse import et, kernels

FRAME = "MOON_ME_DE440_ME421"
RADIUS = 1737.4
COMMON = ("1971-08-06", "1972-01-30", "1974-06-04", "1974-11-29", "1975-05-25", "1975-11-18")
GRID = np.arange(-90.0, 91.0)


def positions(lat, lon):
    a, b = np.radians([lat, lon])
    return RADIUS * np.stack((np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)), axis=-1)


def dot(a, b):
    return np.einsum("...i,...i->...", a, b)


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def state(epoch):
    # Earth and Sun at apparent emission, relative to the lunar center.
    rotation = spice.pxform("J2000", FRAME, epoch)
    result = []
    for body in ("EARTH", "SUN"):
        p, delay = spice.spkpos(body, epoch, "J2000", "CN", "MOON")
        velocity = spice.spkssb(spice.bodn2c(body), epoch - delay, "J2000")[3:]
        result.extend((rotation @ p, rotation @ velocity))
        if body == "EARTH":
            pole = rotation @ spice.pxform("IAU_EARTH", "J2000", epoch - delay)[:, 2]
    return np.array([*result, pole])


def relative(p, velocity, site):
    # A site on the near side sees a slightly later emission time than the center.
    dt = np.linalg.norm(p, axis=-1) - np.linalg.norm(p - site, axis=-1)
    return p - site + velocity * (dt / (spice.clight() + dot(unit(p), velocity)))[..., None]


def margin(earth, sun, pole):
    # Scale the polar axis so Earth is spherical. In that space all tangent
    # planes through the observer have unit normals on one circle.
    a, _, b = spice.bodvrd("EARTH", "RADII", 3)[1]
    scale = a / b
    u = earth + (scale - 1) * dot(earth, pole)[..., None] * pole
    v = sun + (scale - 1) * dot(sun, pole)[..., None] * pole
    z = unit(u)
    axis = dot(z, v)
    transverse = v - z * axis[..., None]
    x = unit(transverse)
    h = a / np.linalg.norm(u, axis=-1)
    r = np.sqrt(1 - h * h)
    length = r * np.linalg.norm(transverse, axis=-1)
    p = h * dot(z, pole)
    q = -r * dot(x, pole)
    w = -r * dot(np.cross(z, x), pole)
    solar = spice.bodvrd("SUN", "RADII", 3)[1][0]

    # Minimize the distance to the transformed solar ellipsoid over plane
    # azimuth. Its support radius along a normal depends on the pole component.
    k = scale * scale - 1
    angle = 0.0
    for _ in range(3):
        c, s = np.cos(angle), np.sin(angle)
        d = p + q * c + w * s
        slope = w * c - q * s
        g = np.sqrt(1 + k * d * d)
        first = length * s - solar * k * d * slope / g
        second = length * c - solar * k * (slope * slope / g**3 + d * (p - d) / g)
        angle = angle - first / second
    d = p + q * np.cos(angle) + w * np.sin(angle)
    return h * axis - length * np.cos(angle) - solar * np.sqrt(1 + k * d * d)


def centers(day, maximum, sites):
    reference = datetime.fromisoformat(maximum)
    times = np.arange(-14400, 14401, 600)
    states = [state(et(reference + timedelta(seconds=int(t)))) for t in times]
    model = CubicSpline(times, states)

    def geometry(t, xyz):
        e, ve, s, vs, pole = np.moveaxis(model(t), -2, 0)
        return relative(e, ve, xyz), relative(s, vs, xyz), pole

    def miss(t):
        earth, sun, _ = geometry(t, sites)
        return np.linalg.norm(unit(earth) - unit(sun), axis=-1) ** 2

    # Quadratic closest approach supplies an interior point for bisection.
    before, mid, after = map(miss, (-1800, 0, 1800))
    near = 900 * (before - after) / (before + after - 2 * mid)
    inside = margin(*geometry(near, sites)) > 0
    xyz = sites[inside]
    t = near[inside]
    contacts = []
    for sign in (-1, 1):
        lo, hi = t.copy(), t + sign * 9000
        if np.any(margin(*geometry(hi, xyz)) >= 0):
            raise ValueError(f"Unbracketed full contact on {day}")
        for _ in range(26):
            trial = (lo + hi) / 2
            valid = margin(*geometry(trial, xyz)) > 0
            lo, hi = np.where(valid, trial, lo), np.where(valid, hi, trial)
        contacts.append((lo + hi) / 2)
    result = np.full(len(sites), np.nan)
    offset = (reference - datetime.fromisoformat(day)).total_seconds()
    result[inside] = offset + np.mean(contacts, axis=0)
    return result


def fit(maps, observed):
    cost = np.mean((maps - observed[:, None, None]) ** 2, axis=0)
    cost[~np.isfinite(cost)] = np.inf
    i, j = np.unravel_index(cost.argmin(), cost.shape)
    lat, lon = GRID[i - 5 : i + 6], GRID[j - 5 : j + 6]
    patch = maps[:, i - 5 : i + 6, j - 5 : j + 6]
    if patch.shape[1:] != (11, 11) or not np.isfinite(patch).all():
        raise ValueError("Grid minimum too close to a boundary")
    fields = [RectBivariateSpline(lat, lon, m, kx=5, ky=5) for m in patch]

    def error(at):
        residuals = np.array([f.ev(*at) for f in fields]) - observed
        return np.mean(residuals**2)

    result = minimize(
        error,
        [GRID[i], GRID[j]],
        method="Nelder-Mead",
        options={"xatol": 1e-8, "fatol": 1e-8, "maxiter": 300},
    )
    if not result.success or max(abs(result.x - np.array([GRID[i], GRID[j]]))) > 4:
        raise ValueError("Grid refinement failed")
    jac = np.array([[f.ev(*result.x, dx=1), f.ev(*result.x, dy=1)] for f in fields])
    jac[:, 1] /= np.cos(np.radians(result.x[0]))
    return result.x, np.sqrt(result.fun), np.linalg.svd(jac, compute_uv=False)


def circle(loc):
    # Test the 100 km criterion as a displacement from the optimum, without
    # using the nominal station location to choose a direction.
    up = positions(*loc) / RADIUS
    east = unit(np.cross([0, 0, 1], up))
    north = np.cross(up, east)
    theta = np.radians(np.arange(360))[:, None]
    tangent = np.sin(theta) * east + np.cos(theta) * north
    return RADIUS * (up * np.cos(100 / RADIUS) + tangent * np.sin(100 / RADIUS))


def distance(loc, xyz):
    chord = np.linalg.norm(positions(*loc) - xyz, axis=-1)
    return 2 * RADIUS * np.arcsin(np.minimum(chord / (2 * RADIUS), 1.0))


def verify():
    with (HERE / "optical-times.csv").open() as fp:
        data = {
            (r["site"], r["date"]): (
                datetime.fromisoformat(r["mid_utc"][:-1]) - datetime.fromisoformat(r["date"])
            ).total_seconds()
            for r in csv.DictReader(fp)
            if r["accepted"] == "1" and r["date"] in COMMON
        }
    dates = {d for s, d in data if s in ("12", "15")}
    with (HERE.parent / "moons.csv").open() as fp:
        maxima = {
            r["maximum"][:10]: r["maximum"]
            for r in csv.DictReader(fp)
            if r["maximum"][:10] in dates
        }
    grid = positions(*np.meshgrid(GRID, GRID, indexing="ij"))
    maps = {
        day: centers(day, maximum, grid.reshape(-1, 3)).reshape(grid.shape[:2])
        for day, maximum in maxima.items()
    }
    with (HERE / "optical-fit.csv").open() as fp:
        reported = {(r["site"], int(r["correction_s"]), r["omit"]): r for r in csv.DictReader(fp)}

    for site in ("12", "15"):
        dates = [d for d in COMMON if (site, d) in data]
        if len(dates) < 4:
            raise ValueError(f"Too few dates for {site}")
        for correction, omit in [(60, ""), (0, ""), *((60, d) for d in dates)]:
            days = [d for d in dates if d != omit]
            times = np.array([data[site, d] for d in days]) - correction
            fields = np.array([maps[d] for d in days])
            loc, rms, sv = fit(fields, times)
            ref = {"12": (-3.0099, -23.4248), "15": (26.13411, 3.62980)}[site]
            km = distance(loc, positions(*ref))
            r = reported.pop((site, correction, omit))
            given = positions(float(r["latitude"]), float(r["east_longitude"]))
            if (
                not np.isfinite([*given, float(r["km"]), float(r["rmse_s"])]).all()
                or int(r["n"]) != len(days)
                or distance(loc, given) > 0.1
                or abs(km - float(r["km"])) > 0.1
                or abs(rms - float(r["rmse_s"])) > 0.01
            ):
                raise ValueError(f"Different fitted result for {site}, {correction}, {omit}")
            print(site, correction, omit, loc.round(5), "km", round(km, 3), "RMSE s", round(rms, 3))

            if omit or correction == 0:
                continue
            # Recompute at these positions without spatial interpolation.
            xyz = np.vstack([positions(*loc), circle(loc)])
            predicted = np.array([centers(d, maxima[d], xyz) for d in days])
            residual = np.sqrt(np.mean((predicted - times[:, None]) ** 2, axis=0))
            if not np.isfinite(residual).all() or abs(residual[0] - rms) > 0.001:
                raise ValueError("Spatial interpolation changed the fit")
            far = fields[:, distance(loc, grid) >= RADIUS * np.radians(10)]
            remote = np.nanmin(np.sqrt(np.mean((far - times[:, None]) ** 2, axis=0)))
            print(
                "  s/degree singular values",
                sv.round(3),
                "best RMSE at 100 km",
                round(min(residual[1:]), 3),
                "best grid RMSE at least 10 degrees away",
                round(remote, 3),
            )
    if reported:
        raise ValueError(f"Unchecked results: {list(reported)}")


if __name__ == "__main__":
    kernels()
    verify()
