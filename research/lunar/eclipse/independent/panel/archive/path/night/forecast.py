"""Fit earlier Apollo 15 readings once, then test later nights and their flanks."""

import argparse
import csv
from datetime import datetime
from pathlib import Path

import numpy as np
from quiet import measure
from spectrum import save

HERE = Path(__file__).parent
YEAR = 365.2422
SYNODIC = 29.530588
CYCLES = {"year": YEAR, "sidereal": 27.32166, "reverse": 1 / (1 / SYNODIC - 1 / YEAR)}


def day(t):
    return (datetime.fromisoformat(t) - datetime(1971, 1, 1)).total_seconds() / 86400


def design(t, period):
    angle = t * (2 * np.pi / period)
    return np.column_stack([np.ones(len(t)), np.cos(angle), np.sin(angle)])


def fit(x, y):
    return np.linalg.lstsq(x, y, rcond=None)[0]


def rmse(e):
    return np.sqrt(np.mean(e**2))


def forecast(check):
    with (HERE / "midnights.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    t = np.array([day(r["utc"]) for r in rows])
    y = np.array([float(r["median_rms"]) for r in rows])
    train = t < day("1975-01-01")
    later = ~train
    year = design(t, YEAR)
    trend = (t - t[0]) / YEAR
    ones = np.ones(len(t))
    models = {
        "mean": ones[:, None],
        "linear": np.column_stack([ones, trend]),
        "year": year,
        "year_trend": np.column_stack([year, trend]),
        "year_harmonic": np.column_stack([year, design(t, YEAR / 2)[:, 1:]]),
        "12_months": design(t, 354.367),
        "eclipse_year": design(t, 346.62),
        "six_years": design(t, YEAR * 6),
    }
    predictions = {name: x @ fit(x[train], y[train]) for name, x in models.items()}
    predictions["last_training"] = ones * y[train][-1]
    predictions["previous"] = np.r_[np.nan, y[:-1]]
    summary = []
    for name, p in predictions.items():
        e = (p - y)[later]
        summary.append([name, len(e), rmse(e), np.mean(abs(e)), np.sum(e**2)])
    save("forecast.csv", "model n rmse mae sse", summary, check)
    nightly = [
        [r["utc"], y[i], *[p[i] for p in predictions.values()]] for i, r in enumerate(rows) if later[i]
    ]
    save("forecast_nights.csv", "utc observed " + " ".join(predictions), nightly, check)


def recordings(check):
    source = {}
    with (HERE / "quiet.csv").open() as fp:
        for r in csv.DictReader(fp):
            if r["minutes"] == "360" and r["screen"] == "clean" and int(r["blocks"]) >= 1080:
                source[r["utc"], int(r["offset_d"])] = [float(r[k]) for k in ("p50", "p10", "p90")]
    # The original quiet table only covers midnight and two days on either side.
    extra = []
    with (HERE / "sampling.csv").open() as fp:
        for r in csv.DictReader(fp):
            offset = int(r["offset_d"])
            if abs(offset) != 1:
                continue
            utc, _, _, _, n, p10, p50, p90, _, digest = next(measure(r, offset))
            if digest != r["sha256"] or n != int(r["blocks"]):
                raise ValueError(f"Different recording at {utc} offset {offset}")
            extra.append([utc, offset, n, p10, p50, p90])
            if n >= 1080:
                source[utc, offset] = [p50, p10, p90]
    save("flanks.csv", "utc offset_d blocks p10 p50 p90", extra, check)
    return source


def paired(check):
    source = recordings(check)
    train = sorted(d for d, k in source if k == 0 and d < "1975")
    t = np.array([day(d) for d in train])
    results = []
    for i, metric in enumerate(("p50", "p10", "p90")):
        y = np.log([source[d, 0][i] for d in train])
        for offset in (0, 2, 1):
            dates = sorted(d for d, k in source if k == offset and d >= "1975" and (d, -k) in source)
            s = np.array([day(d) for d in dates])
            if not dates:
                raise ValueError("No matching dates")
            observed = np.log([source[d, offset][i] for d in dates])
            if offset:
                observed -= np.log([source[d, -offset][i] for d in dates])
            observed -= observed.mean()
            for model, p in CYCLES.items():
                coef = fit(design(t, p), y)
                prediction = design(s + offset, p) @ coef
                if offset:
                    prediction -= design(s - offset, p) @ coef
                prediction -= prediction.mean()
                errors = observed - prediction
                results.append(
                    [
                        metric,
                        offset,
                        model,
                        p,
                        len(train),
                        len(s),
                        rmse(observed),
                        rmse(prediction),
                        rmse(errors),
                        int((abs(errors) < abs(observed)).sum()),
                    ]
                )
    save(
        "alias.csv",
        "metric flank_days model period train test null_rms predicted_rms error_rms wins",
        results,
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    forecast(args.check)
    paired(args.check)
