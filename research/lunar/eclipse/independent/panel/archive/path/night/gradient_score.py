"""Compare heat-flow gradients with the 3–8 to 10–26.5 Hz power ratio."""

from collections import Counter

import numpy as np
from clock_io import day, rows, save

PREDICTORS = ("prior_change", "next_change", "prior_level", "next_level")


def assess(sample, test):
    if test == "commands":
        sample = [r for r in sample if r["outside12"] == "1"]
    if test == "heat":
        sample = [r for r in sample if not r["midnight"].startswith(("1971-08", "1972-02"))]
    if test == "cadence":
        sample = [r for r in sample if r["midnight"] not in fast_nights()]
    group, w = eligible(sample)
    dates = np.array([r["midnight"] for r in group])
    years = np.array([int(d[:4]) for d in dates])
    offsets = np.array([float(r["hours"]) for r in group])
    age = np.array([day(r["center"]) / 365.2422 for r in group])
    phase = 2 * np.pi * age
    bins = offsets[:, None] == np.unique(offsets)
    x = np.column_stack([bins, np.sin(phase), np.cos(phase)])
    if test != "within":
        x = np.column_stack([x, age])
    if test == "quadratic":
        x = np.column_stack([x, age**2])
    mid, high, away, a, b, c, d = np.array(
        [
            [float(r[k]) for k in ("mid", "high", "away_ratio", "pre30", "pre6", "post6", "post30")]
            for r in group
        ]
    ).T
    inputs = np.column_stack([b - a, d - c, b, c])
    outputs = {
        "ratio": np.log(mid / high),
        "mid": np.log(mid),
        "high": np.log(high),
        "away": np.log(away),
    }
    if test == "within":
        x = x[:, 1:]
        for night in np.unique(dates):
            k = dates == night
            for z in (x, inputs, *outputs.values()):
                z[k] -= np.average(z[k], weights=w[k], axis=0)
    root = np.sqrt(w)[:, None]
    x *= root
    inputs *= root
    old = years < 1975
    later = ~old
    n, m = [len(np.unique(dates[k])) for k in (old, later)]
    for label, y in outputs.items():
        if test != "main" and label != "ratio":
            continue
        z = y * root[:, 0]
        for key, p in zip(PREDICTORS, inputs.T, strict=True):
            target = np.column_stack([z, p])
            residual = target[old] - x[old] @ np.linalg.lstsq(x[old], target[old], rcond=None)[0]
            cov = residual.T @ residual
            corr = cov[0, 1] / np.sqrt(cov[0, 0] * cov[1, 1])
            slope = cov[0, 1] / cov[1, 1]
            errors = []
            for design in (x, np.column_stack([x, p])):
                diff = np.empty(len(z))
                for year in np.unique(years):
                    train = old & (years != year)
                    held = years == year
                    beta = np.linalg.lstsq(design[train], z[train], rcond=None)[0]
                    diff[held] = z[held] - design[held] @ beta
                errors.append([np.sqrt(diff[k] @ diff[k] / w[k].sum()) for k in (old, later)])
            base, fitted = np.array(errors)
            change = 100 * (1 - fitted / base)
            yield [
                group[0]["bridge"],
                test,
                label,
                key,
                n,
                old.sum(),
                corr,
                slope,
                base[0],
                fitted[0],
                change[0],
                m,
                later.sum(),
                base[1],
                fitted[1],
                change[1],
            ]


def fast_nights():
    return {r["midnight"] for r in rows("gradient_cadence.csv") if int(r["fast_intervals"]) >= 100}


def eligible(sample):
    counts = Counter((r["midnight"], float(r["hours"]) > 0) for r in sample)
    group = [r for r in sample if min(counts[r["midnight"], s] for s in (False, True)) >= 3]
    dates = np.array([r["midnight"] for r in group])
    offsets = np.array([float(r["hours"]) for r in group])
    w = np.array([0.5 / counts[d, h > 0] for d, h in zip(dates, offsets, strict=True)])
    return group, w


def annual(data):
    fast = fast_nights()
    by_sensor = {b: {r["center"]: r for r in data if r["bridge"] == b} for b in ("TG11", "TG22", "TG12")}
    shared = [
        r
        for t, r in by_sensor["TG11"].items()
        if r["midnight"] < "1975" and all(t in v for v in by_sensor.values())
    ]
    for screen, subset in (
        ("all", shared),
        ("cadence", [r for r in shared if r["midnight"] not in fast]),
    ):
        group, w = eligible(subset)
        h = np.array([float(r["hours"]) for r in group])
        age = np.array([(day(r["center"]) - 31) / 365.2422 for r in group])
        phase = age * 2 * np.pi
        y = np.log([float(r["mid"]) / float(r["high"]) for r in group])
        for order in (1, 2):
            x = np.column_stack([h[:, None] == np.unique(h), age, np.sin(phase), np.cos(phase)])
            if order == 2:
                x = np.column_stack([age**2, x])
            root = np.sqrt(w)

            for name, records in by_sensor.items():
                a, b = np.array(
                    [[float(records[r["center"]][k]) for k in ("pre30", "pre6")] for r in group]
                ).T
                values = np.column_stack([y, b, b - a])
                ratio, level, change = (
                    2 * np.linalg.lstsq(x * root[:, None], values * root[:, None], rcond=None)[0][-1]
                )
                yield [
                    screen,
                    order,
                    name,
                    round(w.sum()),
                    len(group),
                    100 * np.expm1(ratio),
                    level,
                    change,
                ]


def main():
    data = rows("gradient_hours.csv")
    save(
        "gradient_annual.csv",
        "screen drift bridge nights hours ratio_pct level_k_m change_k_m",
        annual(data),
    )
    results = []
    for bridge in ("TG11", "TG22", "TG12"):
        sample = [r for r in data if r["bridge"] == bridge]
        for test in ("main", "within", "quadratic", "commands", "heat", "cadence"):
            results.extend(assess(sample, test))
    save(
        "gradient_scores.csv",
        "bridge sample band predictor nights hours r slope base_rmse new_rmse reduction_pct "
        "later_nights later_hours later_base later_new later_reduction_pct",
        results,
    )


if __name__ == "__main__":
    main()
