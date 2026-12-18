"""Verify fixed 1971–74 temperature fits on the later midnights."""

import numpy as np
from clock_io import day, rows, save
from thermal_history import YEAR


def fit(x, y, train):
    beta = np.linalg.lstsq(x[train], y[train], rcond=None)[0]
    residual = y - x @ beta
    return beta, residual


def comparisons():
    data = [r for r in rows("power_dates.csv") if r["screen"] == "all"]
    dates = [r["utc"] for r in data]
    t = np.array([day(d) for d in dates]) / YEAR
    early = np.array([d < "1975" for d in dates])
    if len(early) != 76 or early.sum() != 42:
        raise ValueError("Unexpected split")
    late = ~early
    trend = np.column_stack([np.ones(len(t)), t])
    annual = np.column_stack([trend, np.cos(2 * np.pi * t), np.sin(2 * np.pi * t)])
    outcomes = ("ratio", "mid", "high")
    y = np.log([[float(r[k]) for k in outcomes] for r in data])
    _, base = fit(annual, y, early)
    rmse = np.sqrt(np.mean(base[late] ** 2, axis=0))
    _, later = fit(annual, y, late)
    profile = rows("shallow_profile.csv")
    scenarios = [
        (
            minutes,
            direction,
            [r for r in profile if int(r["minutes"]) == minutes and r["direction"] == direction],
        )
        for minutes in (30, 15)
        for direction in ("prior", "future")
    ]
    spin = rows("shallow_spin.csv")
    scenarios.extend(
        (30, f"extended_{k}", [r for r in spin if int(r["start_k"]) == k]) for k in (230, 250, 270)
    )
    for minutes, direction, records in scenarios:
        if [r["utc"] for r in records] != dates:
            raise ValueError("Mismatched profile")
        for name, keys in (
            ("gradient", ["gradient_k_m"]),
            ("cooling", ["drop_k"]),
            ("both", ["gradient_k_m", "drop_k"]),
        ):
            field = np.array([[float(r[k]) for k in keys] for r in records])
            _, detrended = fit(annual, field, late)
            _, train_res = fit(annual, field, early)
            seasonal_r2 = 1 - np.var(train_res[early]) / np.var(field[early]) if len(keys) == 1 else ""

            for mode, model in (("add", annual), ("replace", trend)):
                x = np.column_stack([model, field])
                beta, err = fit(x, y, early)
                score = np.sqrt(np.mean(err[late] ** 2, axis=0))
                wins = np.sum(abs(err[late]) < abs(base[late]), axis=0)
                for j, k in enumerate(outcomes):
                    assoc = (
                        np.corrcoef(detrended[late, 0], later[late, j])[0, 1] if len(keys) == 1 else ""
                    )
                    yield [
                        minutes,
                        direction,
                        k,
                        name,
                        mode,
                        beta[-len(keys), j] if name != "cooling" else "",
                        beta[-1, j] if name != "gradient" else "",
                        seasonal_r2,
                        assoc,
                        rmse[j],
                        score[j],
                        100 * (1 - score[j] / rmse[j]),
                        wins[j],
                    ]


if __name__ == "__main__":
    save(
        "shallow_fits.csv",
        "minutes direction outcome term mode gradient_beta cooling_beta train_thermal_r2 late_partial_r calendar_rmse model_rmse gain_pct wins",
        comparisons(),
    )
