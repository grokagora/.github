"""Score frozen forecasts at new hourly offsets, keeping lunar nights as the units."""

import numpy as np
from between_predict import MODELS, OFF
from clock_io import day, rows, save, utc
from crossover import YEAR, block_indices, weights
from crossover_control import HEATER, MOTORS, distances, receipts

DATES = utc[utc >= "1975"]


def read_tables():
    forecasts = rows("between_predictions.csv")
    actual = rows("between_hours.csv")
    expected = [(d, str(h)) for d in DATES for h in OFF]
    for table in (forecasts, actual):
        if [(r["midnight"], r["hours"]) for r in table] != expected:
            raise ValueError("Missing or reordered target hour")
    t = np.array([day(d) for d in DATES])[:, None] + OFF / 24
    for table in (forecasts, actual):
        if not np.allclose(t.ravel(), [day(r["center"]) for r in table], rtol=0, atol=1e-8):
            raise ValueError("Unexpected center")

    def values(table, key):
        return np.array([float(r[key] or "nan") for r in table]).reshape(t.shape)

    estimates = {m: values(forecasts, m) for m in MODELS}
    measured = {k: values(actual, k) for k in ("score", "mid", "high", "mid_away", "high_away")}
    return t, estimates, measured


def eligible(keep, minimum):
    use = np.column_stack([v.sum(1) for v in np.hsplit(keep, 2)]).min(1) >= minimum
    y = np.where(keep[use], 1, np.nan)
    w = np.hstack([weights(side) / 2 for side in np.hsplit(y, 2)])
    return use, w


def forecasts(label, keep, minimum, models, actual):
    use, w = eligible(keep & np.isfinite(actual), minimum)
    dates = DATES[use]
    if not len(dates):
        return
    for side, cols in (("early", slice(0, 3)), ("late", slice(3, 6)), ("pooled", slice(None))):
        mass = w[:, cols]
        mass = mass / mass.sum(axis=1, keepdims=True)
        loss = {}
        for name, pred in models.items():
            error = np.log(actual[use, cols] / pred[use, cols])
            loss[name] = np.nansum(mass * error**2, axis=1)
        for i, d in enumerate(dates):
            yield "night", [label, side, d, *[loss[m][i] for m in MODELS]]
        year = loss["annual"]
        for name in ("flat", "lunar12", "sidereal"):
            other = loss[name]
            delta = other - year
            remove = np.argsort(-delta)
            left = remove[2:]
            lo, hi = np.quantile(delta[block_indices(len(delta))].mean(1), [0.025, 0.975])
            yield (
                "summary",
                [
                    label,
                    side,
                    name,
                    len(dates),
                    (mass > 0).sum(),
                    np.sqrt(year.mean()),
                    np.sqrt(other.mean()),
                    (delta > 0).sum(),
                    lo,
                    hi,
                    " ".join(dates[i][:10] for i in remove[:2]),
                    np.sqrt(year[left].mean()),
                    np.sqrt(other[left].mean()),
                ],
            )


def frequency(label, keep, minimum, t, data):
    use, w = eligible(keep & np.isfinite(data["mid"]), minimum)
    if not use.any():
        return
    x = np.cos((t[use] - day("1972-02-01")) * 2 * np.pi / YEAR)
    x -= (x * w).sum(axis=0) / w.sum(axis=0)
    for screen, tail in (("all", ""), ("away", "_away")):
        a, b = [data[k + tail][use] for k in ("mid", "high")]
        for metric, series in (("mid", a), ("high", b), ("ratio", a / b)):
            y = np.where(w > 0, np.log(series), 0)
            beta = (w * x * y).sum() / (w * x**2).sum()
            yield [label, screen, metric, use.sum(), (w > 0).sum(), 100 * np.expm1(2 * beta)]


def main():
    t, models, data = read_tables()
    dist = distances(receipts(), HEATER | MOTORS, t)
    summary, nights, fits = [], [], []
    for label, minimum, hours in (("main", 2, -1), ("complete", 3, -1), ("12h", 2, 12), ("24h", 2, 24)):
        keep = dist > hours
        for kind, row in forecasts(label, keep, minimum, models, data["score"]):
            (nights if kind == "night" else summary).append(row)
        fits.extend(frequency(label, keep, minimum, t, data))
    save(
        "between_scores.csv",
        "sample side rival nights hours annual_rmse rival_rmse annual_wins mse_lo mse_hi removed annual_trim rival_trim",
        summary,
    )
    save("between_nights.csv", "sample side midnight " + " ".join(MODELS), nights)
    save("between_power.csv", "sample screen metric nights hours feb_pct", fits)


if __name__ == "__main__":
    main()
