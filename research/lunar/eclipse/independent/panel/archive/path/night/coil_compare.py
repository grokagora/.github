"""Estimate February contrasts in the calibration pairs and their adjacent background."""

from datetime import datetime

import numpy as np
from clock_io import day, rows, save
from crossover import YEAR

LABELS = ["mid", "step", "relative", "high", "ratio", "pre", "post", "pre_relative", "post_relative"]


def inputs():
    steps = {r["first"]: r for r in rows("coil_steps.csv") if r["status"] == "ok"}
    backgrounds = rows("coil_neighbors.csv")
    if len(steps) != len(backgrounds):
        raise ValueError("Mismatched coil and background sets")
    sample = []
    for r in backgrounds:
        step = steps[r["first"]]
        if (r["second"], r["midnight"]) != (step["second"], step["midnight"]):
            raise ValueError("Mismatched times")
        if min(int(r[k]) for k in ("n_pre", "n_post")) < 30:
            continue
        a, b = [datetime.fromisoformat(r[k]) for k in ("first", "second")]
        t = (a + (b - a) / 2).isoformat()
        feb = np.cos(2 * np.pi * (day(t) - day("1972-02-01")) / YEAR)
        pre, post, h1, h2 = np.log(
            [float(r[k]) for k in ("mid_pre", "mid_post", "high_pre", "high_post")]
        )
        mid, high = (pre + post) / 2, (h1 + h2) / 2
        coil = (float(step["cubic1"]) + float(step["cubic2"])) / 2
        sample.append(
            [
                r["midnight"],
                t,
                float(step["dt_h"]),
                feb,
                mid,
                coil,
                mid - coil,
                high,
                mid - high,
                pre,
                post,
                pre - coil,
                post - coil,
            ]
        )
    return sorted(sample)


def fit(sample, label, width=12, draws=0):
    dates, ids, counts = np.unique([r[0] for r in sample], return_inverse=True, return_counts=True)
    years = np.array([r[1][:4] for r in sample])
    values = np.array([r[2:] for r in sample])
    bins = np.floor(values[:, 0] / width)
    targets = values[:, 2:]
    model = np.column_stack(
        [values[:, 1], bins[:, None] == np.unique(bins), years[:, None] == np.unique(years)[1:]]
    )
    if np.linalg.matrix_rank(model) == np.linalg.matrix_rank(model[:, 1:]):
        raise ValueError("No estimable annual term")
    freq = np.ones((draws + 1, len(dates)))
    if draws:
        rng = np.random.default_rng(150315)
        groups = np.array([d[:4] for d in dates])
        for year in np.unique(groups):
            group = np.flatnonzero(groups == year)
            freq[1:, group] = rng.multinomial(len(group), np.ones(len(group)) / len(group), draws)
    weights = np.sqrt(freq[:, ids] / counts[ids])
    results = []
    for w in weights:
        beta = np.linalg.lstsq(model * w[:, None], targets * w[:, None], rcond=None)[0]
        results.append(100 * np.expm1(2 * beta[0]))
    for j, key in enumerate(LABELS):
        bounds = np.quantile(np.array(results)[1:, j], [0.025, 0.975]) if draws else ["", ""]
        yield [label, key, len(dates), len(sample), results[0][j], *bounds]


def main():
    sample = inputs()
    save("coil_neighbor_pairs.csv", "midnight center hours feb_cos " + " ".join(LABELS), sample)
    result = list(fit(sample, "main", draws=5000))
    result.extend(fit(sample, "six", 6))
    first = {r[0]: r for r in reversed(sample)}
    result.extend(fit(sorted(first.values()), "first"))
    for year in sorted({r[1][:4] for r in sample}):
        result.extend(fit([r for r in sample if r[1][:4] != year], "drop_" + year))
    save("coil_neighbor_fits.csv", "sample outcome nights pairs feb_pct low high", result)


if __name__ == "__main__":
    main()
