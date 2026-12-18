"""Resample complete nights for the six-offset February power comparison."""

import numpy as np
from between_score import DATES, eligible, read_tables
from clock_io import day, save
from crossover import YEAR, block_indices


def contrasts(x, y, weights):
    # Partial out one baseline per offset separately inside each resample.
    total = weights.sum(axis=-2, keepdims=True)
    # A resample can omit an offset entirely. Its weight is then zero throughout.
    mean = np.sum(weights * x, axis=-2, keepdims=True) / np.where(total > 0, total, 1)
    centered = x - mean
    beta = (weights * centered * y).sum(axis=(-2, -1)) / (weights * centered**2).sum(axis=(-2, -1))
    return 100 * np.expm1(2 * beta)


def ranges():
    t, _, data = read_tables()
    use, w = eligible(np.isfinite(data["mid"]), 2)
    x = np.cos((t[use] - day("1972-02-01")) * 2 * np.pi / YEAR)
    draw = block_indices(len(x))
    for label, suffix in (("all", ""), ("away", "_away")):
        a, b = [data[k + suffix][use] for k in ("mid", "high")]
        for metric, series in (("mid", a), ("high", b), ("ratio", a / b)):
            y = np.where(w > 0, np.log(series), 0)
            fit = contrasts(x, y, w)
            low, high = np.quantile(contrasts(x[draw], y[draw], w[draw]), [0.025, 0.975])
            yield [label, metric, len(x), fit, low, high]
            if label == "all" and metric == "ratio":
                # Display geometric means relative to each offset's fitted mid-season baseline.
                slope = np.log1p(fit / 100) / 2
                base = ((y - slope * x) * w).sum(0) / w.sum(0)
                relative = ((y - base) * w).sum(1)
                trend = (x * w).sum(1) * slope
                save(
                    "between_ratio.csv",
                    "midnight hours ratio_percent fitted_percent",
                    zip(
                        DATES[use],
                        (w > 0).sum(1),
                        100 * np.expm1(relative),
                        100 * np.expm1(trend),
                        strict=True,
                    ),
                )


if __name__ == "__main__":
    save("between_range.csv", "screen metric nights feb_pct low high", ranges())
