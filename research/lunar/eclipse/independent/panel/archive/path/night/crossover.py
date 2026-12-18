"""Cross-predict pre- and post-midnight Apollo 15 hours as fixed in crossover-plan.md."""

from datetime import datetime, timedelta

import numpy as np
from clock_io import day, rows, save, utc

YEAR = 365.2422
PERIODS = {
    "flat": None,
    "annual": YEAR,
    "lunar12": 354.367,
    "sidereal": 27.32166,
    "reverse": 1 / (1 / 29.530588 - 1 / YEAR),
}
SIDES = ("early", "late")
OFFSETS = (1, 2, 3, 3.5, 4, 4.5, 5)


def observations():
    scores = {}
    for r in rows("dial.csv") + rows("minute.csv"):
        if r["method"] != "hour":
            continue
        d, offset = r["midnight"], float(r["offset"])
        center = datetime.fromisoformat(d) + timedelta(days=offset)
        if center.isoformat() != r["center"] or (d, offset) in scores:
            raise ValueError(f"Incorrect center or duplicate for {d} at {offset}")
        good = int(r["clean_blocks"]) >= 180
        scores[d, offset] = np.log(float(r["clean_score"])) if good else np.nan
    offsets = np.outer([-1, 1], OFFSETS)
    t = np.array([day(d) for d in utc])[:, None, None] + offsets
    y = np.array([[[scores[d, o] for o in side] for side in offsets] for d in utc])
    return t, y


def harmonics(t, period):
    phase = 2 * np.pi * t / period
    return np.stack((np.cos(phase), np.sin(phase)), axis=-1)


def weights(y):
    observed = np.isfinite(y)
    return observed / observed.sum(axis=1, keepdims=True)


def coefficients(x, y, w=None):
    if w is None:
        w = weights(y)
    # Remove each offset's own mean before fitting the shared slopes.
    centered = x - (w[..., None] * x).sum(axis=0) / w.sum(axis=0)[:, None]
    residual = y - np.nansum(w * y, axis=0) / w.sum(axis=0)
    design = centered * np.sqrt(w[..., None])
    response = np.nan_to_num(residual) * np.sqrt(w)
    return np.linalg.lstsq(design.reshape(-1, 2), response.ravel(), rcond=None)[0]


def errors(t, y, train, test, period):
    # The target side can set its earlier intercepts, never the transferred slopes.
    x = harmonics(t, period) if period else None
    result = []
    for side in (0, 1):
        signal = 0
        if period:
            source = 1 - side
            beta = coefficients(x[train, source], y[train, source])
            signal = x[:, side] @ beta
        adjusted = y[:, side] - signal
        w = weights(y[train, side])
        intercepts = np.nansum(w * adjusted[train], axis=0) / w.sum(axis=0)
        result.append(adjusted[test] - intercepts)
    return np.stack(result, axis=1)


def phase(t, y, sample):
    x = harmonics(t, YEAR)
    for i, side in enumerate(SIDES):
        cos, sin = coefficients(x[:, i], y[:, i])
        peak = np.arctan2(sin, cos) * YEAR / (2 * np.pi)
        yield [
            sample,
            side,
            len(t),
            np.isfinite(y[:, i]).sum(),
            cos,
            sin,
            peak,
            100 * np.expm1(2 * np.hypot(cos, sin)),
        ]


def block_indices(n):
    rng = np.random.default_rng(1504)
    start = rng.integers(n, size=(10000, (n + 2) // 3, 1))
    return ((start + np.arange(3)) % n).reshape(10000, -1)[:, :n]


def compare(t, y, train, test, variant):
    scores, nights, comparisons = [], [], []
    losses = {}
    for name, period in PERIODS.items():
        residual = errors(t, y, train, test, period)
        mse = np.nanmean(residual**2, axis=2)
        bias = np.nanmean(residual, axis=2)
        losses[name] = np.column_stack((mse, mse.mean(axis=1)))
        for i, side in enumerate((*SIDES, "pooled")):
            key = i if i < 2 else slice(None)
            scores.append(
                [
                    variant,
                    side,
                    name,
                    train.sum(),
                    test.sum(),
                    np.isfinite(residual[:, key]).sum(),
                    np.sqrt(losses[name][:, i].mean()),
                    np.sqrt(np.mean(bias[:, key] ** 2)),
                ]
            )
        if variant == "main":
            for j, d in enumerate(utc[test]):
                nights.append(
                    [
                        d,
                        name,
                        *np.isfinite(residual[j]).sum(axis=1),
                        *mse[j],
                        *bias[j],
                    ]
                )
    if variant in ("main", "complete"):
        n = test.sum()
        index = block_indices(n)
        for name, loss in losses.items():
            if name == "annual":
                continue
            for i, side in enumerate((*SIDES, "pooled")):
                delta = loss[:, i] - losses["annual"][:, i]
                lo, hi = np.quantile(delta[index].mean(axis=1), [0.025, 0.975])
                comparisons.append(
                    [
                        variant,
                        side,
                        name,
                        n,
                        (delta > 0).sum(),
                        delta.mean(),
                        lo,
                        hi,
                    ]
                )
    return scores, nights, comparisons


def main():
    t, y = observations()
    year = np.array([int(d[:4]) for d in utc])
    covered = np.isfinite(y).sum(axis=2).min(axis=1)
    valid = covered >= 4
    samples = {"main": valid, "complete": covered == 7}
    for omit in np.unique(year):
        samples[f"omit_{omit}"] = valid & (year != omit)

    scores, nights, comparisons, peaks = [], [], [], []
    for name, use in samples.items():
        train, test = use & (year < 1975), use & (year >= 1975)
        score, detail, pairs = compare(t, y, train, test, name)
        scores.extend(score)
        nights.extend(detail)
        comparisons.extend(pairs)
        if name == "main":
            peaks.extend(phase(t[train], y[train], "train"))
            peaks.extend(phase(t[test], y[test], "test"))
        peaks.extend(phase(t[use], y[use], name))

    save("crossover.csv", "sample target model train test hours log_rmse nightly_log_rmse", scores)
    save(
        "crossover_nights.csv",
        "utc model n_early n_late mse_early mse_late bias_early bias_late",
        nights,
    )
    save(
        "crossover_comparison.csv",
        "sample target alternative nights annual_wins alt_minus_annual_mse block_lo block_hi",
        comparisons,
    )
    save(
        "crossover_phase.csv",
        "sample side nights hours cos sin peak_day_from_jan1 high_over_low_pct",
        peaks,
    )


if __name__ == "__main__":
    main()
