"""Fit C023, predict the two earlier detections and evaluate the proposed extension."""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from astropy import units as u
from astropy.constants import GM_sun, c
from astropy.coordinates import EarthLocation, get_body_barycentric, get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

REVISION = "8a4843a7ce89b6bf69aca327899eda2b490d9e92"
DIGEST = "16ac42ffbd31b32ba692bc0a165c2ba5982a6c8de8fe1696b4656aaef0c855b7"

iers.conf.auto_download = False
MU = GM_sun.to_value(u.au**3 / u.day**2)
C = c.to_value(u.au / u.day)
ARCSEC = np.rad2deg(1) * 3600
EPOCH = 58415.24492853004
SEED = np.array([25.01652, 19.71602, 9.26603, -0.00180306, 0.00251595, 0.00088605])
SITES = {
    "W84": (289.19358, 0.865572, -0.499793),
    "T09": (204.52396, 0.941711, 0.337239),
    "G37": (248.57779, 0.822900, 0.566927),
}
ROOT = Path(__file__).resolve().parent
G37 = [
    ("G37", 58107.14242, 35 + 53.453 / 240, 15 + 22 / 60 + 43.15 / 3600, np.nan),
    ("G37", 58107.21224, 35 + 53.219 / 240, 15 + 22 / 60 + 41.77 / 3600, np.nan),
]


def decam(filename, ra, dec):
    with (ROOT.parent / filename).open(newline="") as stream:
        return [("W84", float(r["mjd_mid"]), float(r[ra]), float(r[dec]), 0.15)
                for r in csv.DictReader(stream)]


def original(live):
    raw = (ROOT / "positions.csv").read_bytes()
    if live:
        hub = "https://huggingface.co"
        with urlopen(f"{hub}/api/datasets?search=decam-tno-candidates", timeout=30) as reply:
            dataset, = [r["id"] for r in json.load(reply)
                        if r["_id"] == "6b0660f219749bb64a1c31e0"]
        url = f"{hub}/datasets/{dataset}/resolve/{REVISION}/bodies/C023/positions.csv"
        with urlopen(url, timeout=30) as reply:
            full = reply.read(100_000)
        if hashlib.sha256(full).hexdigest() != DIGEST:
            raise ValueError("Unexpected C023 archive revision")
        source = list(csv.DictReader(io.StringIO(full.decode())))
        saved = list(csv.DictReader(io.StringIO(raw.decode())))
        for entry, row in zip(saved, source, strict=True):
            if any(row[key] != value for key, value in entry.items()):
                raise ValueError("Local astrometry differs from source")
    rows = csv.DictReader(io.StringIO(raw.decode()))
    return [(r["site"], float(r["mjd_utc"]), float(r["ra"]), float(r["dec"]),
             float(r["sigma_arcsec"])) for r in rows]


def observer(sites, time):
    lon, rho, z = np.array([SITES[site] for site in sites]).T
    phi = np.deg2rad(lon)
    xyz = 6378137 * np.array([rho * np.cos(phi), rho * np.sin(phi), z])
    locations = EarthLocation.from_geocentric(*xyz, unit=u.m)
    offset = locations.get_gcrs_posvel(time)[0]
    earth = get_body_barycentric("earth", time)
    return (earth + offset).xyz.to_value(u.au).T


def propagate(state, dt):
    r, v = state[:3], state[3:]
    radius = np.linalg.norm(r)
    a = 1 / (2 / radius - (v @ v) / MU)
    n = np.sqrt(MU / a**3)
    x, y = 1 - radius / a, (r @ v) / np.sqrt(MU * a)
    # Solve Kepler's equation for the *change* in eccentric anomaly.
    angle = n * dt
    for _ in range(5):
        s, c = np.sin(angle), np.cos(angle)
        angle -= (angle - x * s + y * (1 - c) - n * dt) / (1 - x * c + y * s)
    f = 1 - (a / radius) * (1 - np.cos(angle))
    g = dt + (np.sin(angle) - angle) / n
    return np.outer(f, r) + np.outer(g, v)


def perturbed_orbit(dt, obs):
    # Moving mass centres in a barycentric frame include the Sun's reflex motion.
    mass = {
        "sun": 1.3271244004127942e11, "mercury": 22031.868551, "venus": 324858.592,
        "earth-moon-barycenter": 398600.435507 + 4902.800118, "mars": 42828.375816,
        "jupiter": 126712764.1, "saturn": 37940584.8418, "uranus": 5794556.4,
        "neptune": 6836527.10058,
    }
    parameters = np.array(list(mass.values())) * (u.km**3 / u.s**2).to(u.au**3 / u.day**2)
    days = np.arange(np.floor(dt.min()) - 2, np.ceil(dt.max()) + 3)
    times = Time(EPOCH + days, format="mjd", scale="tdb")
    centres = [get_body_barycentric(body, times).xyz.to_value(u.au).T for body in mass]
    interpolate = CubicSpline(days, np.stack(centres, axis=1))
    sun = interpolate(0)[0]
    velocity = interpolate(0, 1)[0]

    def acceleration(day, state):
        delta = interpolate(day) - state[:3]
        force = parameters / np.linalg.norm(delta, axis=1)**3
        return np.concatenate([state[3:], force @ delta])

    def orbit(state):
        start = state + np.concatenate([sun, velocity])
        positions = np.empty((len(dt), 3))
        for end, mask in ((days[0], dt < 0), (days[-1], dt >= 0)):
            solution = solve_ivp(acceleration, (0, end), start, method="DOP853",
                                 rtol=2e-12, atol=1e-14, dense_output=True)
            if not solution.success:
                raise RuntimeError(solution.message)
            delay = 0
            for _ in range(4):
                positions[mask] = solution.sol(dt[mask] - delay)[:3].T
                delay = np.linalg.norm(positions[mask] - obs[mask], axis=1) / C
        return positions - obs

    return orbit


def model(rows, planets=False):
    sites, mjd, ra, dec, sigma = zip(*rows)
    t = Time(mjd, format="mjd", scale="utc")
    observer_xyz = observer(sites, t)
    sun, speed = get_body_barycentric_posvel("sun", t)
    earth = observer_xyz - sun.xyz.to_value(u.au).T
    velocity = speed.xyz.to_value(u.au / u.day).T
    dt = t.tdb.mjd - EPOCH
    ra, dec = np.deg2rad([ra, dec])

    def kepler(state):
        delay = np.zeros_like(dt)
        for _ in range(4):
            vec = propagate(state, dt - delay) - earth - velocity * delay[:, None]
            delay = np.linalg.norm(vec, axis=1) / C
        return vec

    orbit = perturbed_orbit(dt, observer_xyz) if planets else kepler

    def residual(state):
        x, y, z = orbit(state).T
        east = (np.arctan2(y, x) - ra) * np.cos(dec)
        north = np.arctan2(z, np.hypot(x, y)) - dec
        return np.column_stack((east, north)) * ARCSEC

    return residual, np.array(sigma)


def fit(residual, sigma, use, seed):
    solution = least_squares(lambda p: (residual(p)[use] / sigma[use, None]).ravel(),
                             seed, jac="3-point", x_scale="jac", diff_step=1e-5, xtol=1e-12)
    if not solution.success:
        raise RuntimeError(solution.message)
    return solution


def axes(residual, result, selection):
    # Propagate the formal state covariance to each prediction in the sky plane.
    covariance = np.linalg.inv(result.jac.T @ result.jac)
    columns = []
    for step in np.diag(result.x * 1e-5):
        diff = residual(result.x + step) - residual(result.x - step)
        columns.append(diff[selection] / (2 * step.sum()))
    jac = np.stack(columns, axis=-1)
    return np.sqrt(np.linalg.eigvalsh(jac @ covariance @ jac.transpose(0, 2, 1)))


def evaluate(rows, detections, planets):
    n = len(rows)
    july, first, second = detections
    sample = rows + [first, second, july, *G37]
    original = np.arange(len(sample)) < n
    extended = np.arange(len(sample)) < n + 2
    measured = []
    residual, sigma = model(sample, planets)
    baseline = fit(residual, sigma, original, SEED)
    updated = fit(residual, sigma, extended, baseline.x)
    for label, result in (("original", baseline), ("extended", updated)):
        delta = residual(result.x)
        separation = np.linalg.norm(delta, axis=1)
        rms = np.sqrt(np.mean(separation[original]**2))
        r, v = result.x[:3], result.x[3:]
        a = 1 / (2 / np.linalg.norm(r) - (v @ v) / MU)
        e = np.sqrt(1 - np.linalg.norm(np.cross(r, v))**2 / (MU * a))
        print("Planetary" if planets else "Kepler", label,
              f"a={a:.5f} au  e={e:.6f}  original RMS={rms:.5f} arcsec")
        print("Oct 2017, July 2016, Dec 2017", separation[n:])
        if planets:
            predicted = ~original if label == "original" else ~extended
            print("Formal prediction axes (minor, major)", axes(residual, result, predicted))
        measured.append([rms, *separation[n:]])

    if not planets:
        return measured
    for error in (0.075, 0.30):
        errors = sigma.copy()
        errors[n:n + 2] = error
        check = fit(residual, errors, extended, updated.x)
        sep = np.linalg.norm(residual(check.x)[~extended], axis=1)
        print(f"October σ={error}  held-out offsets", sep)

    for index, row in enumerate(rows):
        use = extended.copy()
        use[index] = False
        check = fit(residual, sigma, use, updated.x)
        sep = np.linalg.norm(residual(check.x)[~extended], axis=1)
        print(f"Omit MJD {row[1]:.5f}  held-out offsets", sep)
    return measured


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="compare positions.csv to the source release")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = original(args.live)
    matches = decam("c023/matches.csv", "ra", "dec")
    evaluate(rows, matches, planets=False)
    measured = evaluate(rows, matches, planets=True)

    july, first, second = decam("pixels/peaks.csv", "peak_ra", "peak_dec")
    sample = rows + [first, second, july, *G37]
    residual, sigma = model(sample, planets=True)
    mask = np.arange(len(sample)) < len(rows) + 2
    pixel_checks = []
    for omit_blend in (False, True):
        if omit_blend:
            mask &= np.array([round(row[1], 5) != 58433.23215 for row in sample])
        result = fit(residual, sigma, mask, SEED)
        error = np.linalg.norm(residual(result.x)[-3:], axis=1)
        pixel_checks.append(error)
        print("Pixel fit, blend omitted" if omit_blend else "Pixel fit", error)

    if args.check:
        np.testing.assert_allclose(pixel_checks, [
            [0.11821, 0.09870, 0.07147],
            [0.27544, 0.02022, 0.03692],
        ], atol=0.001, rtol=0)
        np.testing.assert_allclose(measured, [
            [0.26230, 4.01295, 4.04291, 7.99640, 3.83030, 3.86371],
            [0.26897, 0.06143, 0.05452, 0.13979, 0.08968, 0.06142],
        ], atol=0.001, rtol=0)


if __name__ == "__main__":
    main()
