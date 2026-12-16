"""Fit trapezoidal eclipse templates to ZTF r-band survey measurements."""

import csv
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
INITIAL = {
    826213100005356: [5.91646, 58788.92135, .50, .85, .17, .060, .060, .010, .010],
    826214200011386: [5.01814, 58785.11755, .50, .32, .24, .080, .080, .010, .010],
    848205400006414: [12.14818, 59046.51709, .50, .52, .52, .085, .085, .01, .01],
}


def trapezoid(x, w, flat):
    return np.clip((w - np.abs(x)) / (w - flat), 0, 1)


def model(p, t):
    period, epoch, second, depth1, depth2, width1, width2, flat1, flat2 = p
    elapsed = (t - epoch + period * .25) % period - period * .25
    return (depth1 * trapezoid(elapsed, width1, flat1)
            + depth2 * trapezoid(elapsed - period * second, width2, flat2))


def fit(oid, t, d):
    p = INITIAL[oid]
    lb = [p[0] - .0005, p[1] - .05, .46, .01, .01, .035, .035, 0, 0]
    ub = [p[0] + .0005, p[1] + .05, .54, 1.5, 1.5, .25, .25, .034, .034]
    result = least_squares(lambda x: model(x, t) - d, p, bounds=(lb, ub),
                           x_scale="jac", loss="soft_l1", f_scale=.03, xtol=1.e-14, max_nfev=1000)
    if not result.success:
        raise ValueError(f"Non-convergent fit for {oid}")
    return result.x


def observations():
    oid, t, mag = np.loadtxt(HERE / "ztf.csv.gz", skiprows=1, delimiter=",", unpack=True)
    for code in np.unique(oid):
        use = oid == code
        yield int(code), t[use], mag[use] - np.median(mag[use])


if __name__ == "__main__":
    with (HERE / "predictions.csv").open(newline="") as stream:
        fixed = {int(r["oid"]): r for r in csv.DictReader(stream)}
    keys = "period_day primary_hmjd second_phase primary_mag second_mag".split()
    for code, t, d in observations():
        if code not in fixed:
            continue
        x = fit(code, t, d)
        expected = [float(fixed[code][k]) for k in keys]
        np.testing.assert_allclose(x[:5], expected, rtol=0, atol=1e-6)
        print(code, len(t), *np.round(x[:5], 8))
