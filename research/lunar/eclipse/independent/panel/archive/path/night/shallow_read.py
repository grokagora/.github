"""Simulate a shallow regolith profile from direct sunlight at Apollo 15."""

import numpy as np
from clock_io import day, rows, save
from illumination import GEOMETRY, eclipse, flux, sun
from scipy.linalg.lapack import dgtsv

Z = (
    np.array(
        [
            0,
            3,
            6,
            10,
            15,
            20,
            30,
            40,
            50,
            60,
            80,
            100,
            125,
            150,
            180,
            220,
            270,
            330,
            400,
            480,
            570,
            670,
            780,
            900,
            1050,
        ]
    )
    / 1000
)
IR = 0.95 * 5.670374419e-8
FIRST = -1000
LAST = 3000


def illumination(first):
    eclipse.kernels()
    t = np.arange(first * 24, LAST * 24 + 1) / 24
    light = 1361 * (1 - 0.12) * flux("S15", sun(t))
    events = rows(GEOMETRY.resolve() / "curves.csv")
    masked = [
        (day(r["utc"]), float(r["fraction"]))
        for r in events
        if r["station"] == "S15" and float(r["fraction"]) > 0
    ]
    return t, light, np.array(masked).T


def forcing(source, minutes):
    t, light, (times, loss) = source
    first = int(t[0])
    steps = 1440 // minutes
    position = first + (np.arange((LAST - first) * steps) + 0.5) / steps
    fraction = np.bincount(
        np.floor((times - first) * steps + 1e-6).astype(int),
        weights=loss / minutes,
        minlength=len(position),
    )
    if fraction.max() > 1.00001:
        raise ValueError("Invalid occultation")
    return np.interp(position, t, light) * (1 - fraction)


def simulate(q, z, dt, indices, initial):
    # Nodal heat capacities use half cells at the surface and base.
    dz = np.diff(z)
    rho = 1800 - 700 * np.exp(-z / 0.06)
    mass = rho * np.diff(np.r_[0, (z[:-1] + z[1:]) / 2, z[-1]]) / dt
    contact = (0.0034 - (0.0034 - 0.00074) * np.exp(-(z[:-1] + z[1:]) / 0.12)) / dz
    temp = np.full(len(z), initial, dtype=float)
    b = np.searchsorted(z, 0.05)
    ids = np.zeros(len(q) + 1, dtype=bool)
    ids[indices] = True
    result = np.empty((len(indices), 2))
    n = 0
    for i, energy in enumerate(q, 1):
        cp = -3.6125 + temp * (2.7431 + temp * (0.0023616 + temp * (-1.234e-5 + temp * 8.9093e-9)))
        inertia = mass * cp
        edge = contact * (1 + 2.7 * ((temp[1:] + temp[:-1]) / 700) ** 3)
        diagonal = inertia.copy()
        diagonal[:-1] += edge
        diagonal[1:] += edge
        # Linearize outgoing radiation implicitly about the previous surface temperature.
        k = IR * temp[0] ** 3
        diagonal[0] += 4 * k
        rhs = inertia * temp
        rhs[0] += energy + 3 * k * temp[0]
        rhs[-1] += 0.018
        _, _, _, temp, status = dgtsv(-edge, diagonal, -edge, rhs, overwrite_d=1, overwrite_b=1)
        if status:
            raise ValueError("Singular heat balance")
        if ids[i]:
            result[n] = temp[0], temp[b]
            n += 1
    if n != len(indices) or np.any(~np.isfinite(result)) or np.any(result < 45) or np.any(result > 450):
        raise ValueError("Invalid modeled temperatures")
    return result[np.argsort(np.argsort(indices))]


def measurements(stamps, source, minutes, z, initial=250, check=False):
    cadence = 1440 // minutes
    ids = np.rint((np.array([day(t) for t in stamps]) - source[0][0]) * cadence).astype(int)
    q = forcing(source, minutes)
    for name, power, samples in (("prior", q, ids), ("future", q[::-1], len(q) - ids)):
        if check and name == "future":
            continue
        pair = simulate(power, z, minutes * 60, np.r_[samples, samples - cadence], initial)
        now, prev = np.split(pair, 2)
        for t, (a, b), c in zip(stamps, now, prev[:, 0], strict=True):
            yield [minutes, name, t, a, b, (b - a) / 0.05, c - a]


if __name__ == "__main__":
    stamps = [r["utc"] for r in rows("power_dates.csv") if r["screen"] == "all"]
    source = illumination(FIRST)
    fine = np.sort(np.r_[Z, (Z[1:] + Z[:-1]) / 2])
    model = list(measurements(stamps, source, 30, Z))
    model.extend(measurements(stamps, source, 15, fine))
    save("shallow_profile.csv", "minutes direction utc surface_k at5_k gradient_k_m drop_k", model)
    extended = illumination(FIRST - 1500)
    checks = (
        [start, *record[2:]]
        for start in (230, 250, 270)
        for record in measurements(stamps, extended, 30, Z, start, True)
    )
    save("shallow_spin.csv", "start_k utc surface_k at5_k gradient_k_m drop_k", checks)
