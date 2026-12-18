"""Reproduce the alternate forecast dates and baseline matching at lunar midnight."""

import numpy as np
from clock_io import rows, save
from forecast import YEAR, day, design, fit, rmse


def errors(t, y, cut):
    train = t < day(f"{cut}-01-01")
    later = y[~train]
    mean = later - y[train].mean()
    models = []
    for period in (YEAR, 354.367):
        x = design(t, period)
        models.append(later - x[~train] @ fit(x[train], y[train]))
    year, lunar = models
    return [
        cut,
        int(train.sum()),
        len(later),
        rmse(mean),
        rmse(year),
        rmse(lunar),
        abs(year).mean(),
        abs(lunar).mean(),
        int((abs(year) < abs(lunar)).sum()),
    ]


def forecasts():
    raw = rows("midnights.csv")
    clean = [
        r
        for r in rows("quiet.csv")
        if r["minutes"] == "360" and r["offset_d"] == "0" and r["screen"] == "clean" and r["p50"]
    ]
    for metric in ("median_rms", "p10", "p50", "p90"):
        data = raw if metric == "median_rms" else clean
        t = np.array([day(r["utc"]) for r in data])
        y = np.array([float(r[metric]) for r in data])
        for cut in range(1973, 1978):
            yield [metric, *errors(t, y, cut)]
    ratios = [r for r in rows("power_dates.csv") if r["screen"] == "all"]
    t = np.array([day(r["utc"]) for r in ratios])
    y = np.log([float(r["ratio"]) for r in ratios])
    yield ["log_ratio", *errors(t, y, 1975)]


def baseline():
    means = {r["midnight"]: float(r["mean"]) for r in rows("offset_days.csv") if r["offset_d"] == "0"}
    data = [r for r in rows("power_dates.csv") if r["screen"] == "all"]
    x = np.array([float(r["feb_cos"]) for r in data])
    y = np.log([float(r["ratio"]) for r in data])
    bins = np.floor([10 * means.get(r["utc"], np.nan) for r in data])
    z = np.column_stack((x, y))
    for adjust in (False, True):
        pairs = z - z.mean(axis=0)
        if adjust:
            groups = [z[bins == b] for b in np.unique(bins[np.isfinite(bins)])]
            pairs = np.concatenate([g - g.mean(axis=0) for g in groups if len(g) >= 2])
        phase, value = pairs.T
        slope = (phase @ value) / (phase @ phase)
        yield ["within" if adjust else "all", len(pairs), 100 * np.expm1(2 * slope)]


if __name__ == "__main__":
    save(
        "rounds.csv",
        "metric cut train later mean_rmse year_rmse lunar_rmse year_mae lunar_mae year_closer",
        forecasts(),
    )
    save("rounds_ratio.csv", "group n feb_pct", baseline())
