"""Compare a seasonal displacement of the nightly profile with two vertical changes."""

import numpy as np
from clock_io import day, save, utc
from crossover import OFFSETS, YEAR, block_indices, harmonics, observations, weights
from scipy.optimize import least_squares

X = np.outer([-1, 1], OFFSETS).ravel()
SEASON = harmonics(np.array([day(d) for d in utc]), YEAR)
FEB = harmonics(np.array(day("1972-02-01")), YEAR)
MODELS = ("flat", "vertical_log", "shift", "sunset", "vertical_raw")
METRICS = ("shape", "overall", "level")


def night_weights(data):
    sides = np.hsplit(data, 2)
    if any((~np.isfinite(side)).all(axis=1).any() for side in sides):
        raise ValueError("Both sides required")
    return np.hstack([weights(side) / 2 for side in sides])


def slot_means(data, w):
    return np.nansum(data * w, axis=0) / w.sum(axis=0)


def effect(model, profile, season, beta):
    change = (season @ beta)[:, None]
    if model in ("shift", "sunset"):
        return profile(X - change) - profile(X)
    if model == "vertical_raw":
        return np.log1p(change / np.exp(profile(X)))
    return np.broadcast_to(change, (len(season), len(X)))


def fit(model, profile, train, data):
    y = data[train]
    w = night_weights(y)

    def loss(beta):
        adjusted = y - effect(model, profile, SEASON[train], beta)
        residual = adjusted - slot_means(adjusted, w)
        return (np.sqrt(w) * np.nan_to_num(residual)).ravel()

    def jacobian(beta):
        change = (SEASON[train] @ beta)[:, None]
        if model == "shift":
            slope = -profile.deriv()(X - change)
        elif model == "vertical_raw":
            slope = 1 / (np.exp(profile(X)) + change)
        else:
            slope = np.ones_like(y)
        gradient = slope[..., None] * SEASON[train, None, :]
        mean = (w[..., None] * gradient).sum(axis=0) / w.sum(axis=0)[:, None]
        return ((mean - gradient) * np.sqrt(w[..., None])).reshape(-1, 2)

    if model == "flat":
        beta = np.zeros(2)
    elif model == "sunset":
        beta = FEB * (0.67 / 24)
    else:
        bound = np.exp(profile(X)).min() / 4 if model == "vertical_raw" else np.inf
        result = least_squares(
            loss,
            np.zeros(2),
            jac=jacobian,
            bounds=(-bound, bound),
            ftol=1e-13,
            xtol=1e-13,
            gtol=1e-13,
        )
        if not result.success:
            raise RuntimeError(result.message)
        beta = result.x
    change = effect(model, profile, SEASON, beta)
    baseline = slot_means(y - change[train], w)
    return beta, baseline + change


def evaluate(y, prediction, inner):
    test_y = y.copy()
    if inner:
        test_y[:, np.abs(X) > 4] = np.nan
    w = night_weights(test_y)
    residual = np.nan_to_num(test_y - prediction)
    bias = (residual * w).sum(axis=1)
    shape = (((residual - bias[:, None]) ** 2) * w).sum(axis=1)
    return np.column_stack((shape, shape + bias**2, bias**2)), int(np.count_nonzero(w))


def run(sample, degree, train, test, y):
    levels = slot_means(y[train], night_weights(y[train]))
    profile = np.polynomial.Polynomial.fit(X, levels, degree).convert()
    scores, profiles, comparisons, nights = [], [], [], []
    loss = {}
    for model in MODELS:
        beta, prediction = fit(model, profile, train, y)
        losses, hours = evaluate(y[test], prediction[test], sample == "inner")
        loss[model] = losses
        contrast = np.diff(effect(model, profile, np.stack((-FEB, FEB)), beta), axis=0)[0]
        shift = model in ("shift", "sunset")
        scores.append(
            [
                sample,
                model,
                train.sum(),
                test.sum(),
                hours,
                *np.sqrt(losses.mean(axis=0)),
                *beta,
                24 * np.linalg.norm(beta) if shift else "",
                48 * FEB @ beta if shift else "",
                100 * np.expm1(contrast.mean()),
            ]
        )
        if sample == "main":
            for j in np.argsort(X):
                profiles.append(
                    [
                        model,
                        X[j],
                        levels[j],
                        profile(X[j]),
                        profile.deriv()(X[j]),
                        100 * np.expm1(contrast[j]),
                    ]
                )
            for date, errors in zip(utc[test], losses, strict=True):
                nights.append([date, model, *errors])
    if sample == "main":
        indices = block_indices(test.sum())
        for model in MODELS:
            if model == "vertical_log":
                continue
            for metric, delta in zip(METRICS, (loss[model] - loss["vertical_log"]).T, strict=True):
                bounds = np.quantile(delta[indices].mean(axis=1), [0.025, 0.975])
                comparisons.append(
                    [
                        model,
                        metric,
                        test.sum(),
                        (delta < 0).sum(),
                        delta.mean(),
                        *bounds,
                    ]
                )
    return scores, profiles, comparisons, nights


def main():
    _, data = observations()
    y = data.reshape(len(utc), -1)
    if np.isfinite(y).sum() != 1020:
        raise ValueError("Changed inputs")
    all_nights = np.ones(len(utc), dtype=bool)
    year = np.array([int(d[:4]) for d in utc])
    variants = [
        ("main", 3, all_nights),
        ("linear", 1, all_nights),
        ("quadratic", 2, all_nights),
        ("inner", 3, all_nights),
        ("complete", 3, np.isfinite(y).all(axis=1)),
    ]
    variants.extend((f"omit_{yr}", 3, year != yr) for yr in np.unique(year))
    scores, profiles, comparisons, nights = [], [], [], []
    for sample, degree, mask in variants:
        result = run(sample, degree, mask & (year < 1975), mask & (year >= 1975), y)
        for dest, records in zip((scores, profiles, comparisons, nights), result, strict=True):
            dest.extend(records)
    save(
        "profile_shift.csv",
        "sample model train test test_hours shape_rmse overall_rmse level_rmse cos sin "
        "shift_amp_h feb_minus_aug_h feb_minus_aug_pct",
        scores,
    )
    save(
        "profile_levels.csv",
        "model offset train_log profile_log slope_per_day feb_minus_aug_pct",
        profiles,
    )
    save(
        "profile_comparison.csv",
        "model metric nights wins mse_minus_vertical_log block_lo block_hi",
        comparisons,
    )
    save("profile_nights.csv", "utc model shape_mse overall_mse level_mse", nights)


if __name__ == "__main__":
    main()
