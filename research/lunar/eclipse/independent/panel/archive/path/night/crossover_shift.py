"""Exploratory phase check from phase-note.md using the crossover schedule."""

import numpy as np
from clock_io import save, utc
from crossover import (
    PERIODS,
    YEAR,
    block_indices,
    coefficients,
    harmonics,
    observations,
    weights,
)


def shift(x, y):
    early, late = [coefficients(x[:, i], y[:, i]) for i in (0, 1)]
    return np.angle(complex(*late) / complex(*early)) * YEAR / (2 * np.pi)


def model_shift(x, t, y, period):
    z = harmonics(t, period)
    n = len(y)
    w = np.hstack([weights(y[:, i]) for i in (0, 1)])
    beta = coefficients(z.reshape(n, -1, 2), y.reshape(n, -1), w)
    delta = shift(x, np.where(np.isfinite(y), z @ beta, np.nan))
    return 0.0 if abs(delta) < 1e-10 else delta


def evaluate(t, y):
    x = harmonics(t, YEAR)
    n = len(y)
    values = np.array([shift(x[k], y[k]) for k in block_indices(n)])
    models = [model_shift(x, t, y, p) for p in PERIODS.values() if p]
    return [n, shift(x, y), *np.quantile(values, [0.025, 0.975]), *models]


def main():
    t, y = observations()
    count = np.isfinite(y).sum(axis=2).min(axis=1)
    groups = {
        "main": count >= 4,
        "complete": count == 7,
        "train": (count >= 4) & (utc < "1975"),
        "test": (count >= 4) & (utc >= "1975"),
    }
    save(
        "crossover_shift.csv",
        "sample nights observed_days block_lo block_hi annual lunar12 sidereal reverse",
        [[name, *evaluate(t[k], y[k])] for name, k in groups.items()],
    )


if __name__ == "__main__":
    main()
