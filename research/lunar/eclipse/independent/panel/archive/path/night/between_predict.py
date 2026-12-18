"""Freeze Apollo 15 hourly forecasts without seeing the six target offsets."""

from datetime import datetime, timedelta

import numpy as np
from clock_io import day, save, utc
from crossover import OFFSETS, PERIODS, coefficients, harmonics, observations, weights

OFF = np.array([-60, -36, -18, 18, 36, 60])
MODELS = ("flat", "annual", "lunar12", "sidereal")


def forecasts():
    t, y = observations()
    train = utc < "1975"
    t, y = (v[train].reshape(train.sum(), -1) for v in (t, y))
    w = np.hstack([weights(side) / 2 for side in np.hsplit(y, 2)])
    x = np.outer([-1, 1], OFFSETS).ravel()
    order = np.argsort(x)
    future = utc[~train]
    centers = np.array([day(d) for d in future])[:, None] + OFF / 24
    pred = {}
    for model in MODELS:
        period = PERIODS[model]
        known, forecast = 0, np.zeros_like(centers)
        if period:
            basis = harmonics(t, period)
            beta = coefficients(basis, y, w)
            known = basis @ beta
            forecast = harmonics(centers, period) @ beta
        intercepts = np.nansum(w * (y - known), axis=0) / w.sum(axis=0)
        pred[model] = np.exp(forecast + np.interp(OFF / 24, x[order], intercepts[order]))
    for i, d in enumerate(future):
        for j, hours in enumerate(OFF):
            center = datetime.fromisoformat(d) + timedelta(hours=int(hours))
            yield [d, hours, center.isoformat(), *(pred[m][i, j] for m in MODELS)]


if __name__ == "__main__":
    save("between_predictions.csv", "midnight hours center " + " ".join(MODELS), forecasts())
