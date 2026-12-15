"""Neptune resonance tests for two fixed candidate orbits."""

import argparse
import csv
from pathlib import Path
import sys

import numpy as np
from jplephem.spk import SPK
import rebound

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import trajectory
from nights import forecast

KERNEL = HERE / ".raw/de440s.bsp"
AU = 149597870.7
YEAR = 365.25
EPS = np.deg2rad(84381.448 / 3600)
TO_ECLIPTIC = np.array([[1., 0, 0], [0, np.cos(EPS), -np.sin(EPS)], [0, np.sin(EPS), np.cos(EPS)]])
GM = np.array([1.3271244004127942e11, 22031.868551, 324858.592, 398600.435507 + 4902.800118,
               42828.375816, 126712764.1, 37940584.8418, 5794556.4, 6836527.10058])


def variants(name):
    orbit, rows, fit = trajectory.solve(name) if name == "C023" else forecast.solution()
    released = rows[:14 if name == "C023" else 9]
    residual, sigma = orbit.model(released, planets=True)
    original = orbit.fit(residual, sigma, np.isfinite(sigma), fit.x)
    covariance = np.linalg.inv(fit.jac.T @ fit.jac)
    r, v = fit.x[:3], fit.x[3:]
    # Gradient of a divided by 2a². The normalization removes the scalar.
    g = np.r_[r / np.linalg.norm(r)**3, v / orbit.MU]
    delta = 3 * covariance @ g / np.sqrt(g @ covariance @ g)
    return orbit.EPOCH + 2400000.5, {
        "nominal": fit.x, "low": fit.x - delta, "high": fit.x + delta, "released": original.x,
    }


def setup(jd, states, step):
    with SPK.open(str(KERNEL)) as kernel:
        ssb = np.array([kernel[0, i].compute_and_differentiate(jd) for i in [10, *range(1, 9)]]) / AU
    centre = np.average(ssb[:5], axis=0, weights=GM[:5])
    sim = rebound.Simulation()
    sim.G = GM[0] * (86400 * YEAR)**2 / AU**3

    def add(gm, state):
        (x, y, z), vel = state @ TO_ECLIPTIC
        vx, vy, vz = vel * YEAR
        sim.add(m=gm / GM[0], x=x, y=y, z=z, vx=vx, vy=vy, vz=vz)

    add(GM[:5].sum(), centre)
    for gm, state in zip(GM[5:], ssb[5:], strict=True):
        add(gm, state)
    for state in states.values():
        add(0., ssb[0] + state.reshape(2, 3))
    sim.N_active = 5
    sim.move_to_com()
    sim.integrator = "whfast"
    sim.dt = step
    sim.ri_whfast.safe_mode = 0
    sim.ri_whfast.keep_unsynchronized = 1
    return sim


def angles(name, jd, states, step, times):
    sim = setup(jd, states, step)
    q = 2 if name == "C023" else 1
    sample = np.zeros((len(times), len(states)))
    axes = [p.orbit(primary=sim.com()).a for p in sim.particles[5:]]
    for i, t in enumerate(times):
        if i:
            sim.integrate(float(t), exact_finish_time=0)
            sim.synchronize()
            if sim.t != t:
                raise RuntimeError("Integration time drift")
        primary = sim.particles[0]
        neptune = sim.particles[4].orbit(primary=primary)
        for k, body in enumerate(sim.particles[5:]):
            o = body.orbit(primary=primary)
            phi = 3 * o.l - q * neptune.l - (3 - q) * o.pomega
            sample[i, k] = np.rad2deg(phi) % 360
    return axes, sample.T


def gap(a):
    s = np.sort(a)
    return np.max(np.diff(s, append=s[0] + 360))


def measure(a):
    unwrapped = np.unwrap(a, period=360)
    width = (len(a) - 1) // 10
    gaps = [gap(a[i:i + width + 1]) for i in range(0, len(a) - 1, width)]
    turns = np.diff(unwrapped[::width]) / 360
    full = gap(a)
    max_turns = np.max(np.abs(turns))
    confined = min(full, min(gaps)) > 30 and max_turns < 1
    return [f"{full:.3f}", f"{min(gaps):.3f}", f"{max_turns:.4f}", int(confined)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--myr", type=int, choices=[1, 10], default=1)
    args = parser.parse_args()
    times = np.arange(0, args.myr * 1_000_000 + 1, 100)
    report = csv.writer(sys.stdout, lineterminator="\n")
    report.writerow(["candidate", "fit", "step_yr", "initial_barycentric_a_au", "gap_deg",
                     "min_block_gap_deg", "max_abs_block_turns", "confined"])
    for name in ("C023", "C024"):
        jd, states = variants(name)
        for step in (0.5, 0.25):
            if step == 0.25:
                states = {"nominal": states["nominal"]}
            axes, series = angles(name, jd, states, step, times)
            np.savez(HERE / f".raw/{name}-{step}-{args.myr}.npz", year=times, **dict(zip(states, series, strict=True)))
            for label, axis, sample in zip(states, axes, series, strict=True):
                report.writerow([name, label, step, f"{axis:.6f}", *measure(sample)])
            sys.stdout.flush()


if __name__ == "__main__":
    main()
