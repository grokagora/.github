"""Match screened Apollo 15 band ratios with the separate heat-flow probes."""

from collections import Counter
from datetime import datetime
from hashlib import sha256

import numpy as np
from between_read import regular_blocks
from clock_io import HERE, day, rows, save
from obspy import UTCDateTime, read
from spectrum import AWAY, BAND, HZ, spectrum

TABLES = {
    "a15p1f1": ("19cdaa250bd274a7a5cc50cea4d56231b03e4bff299188efa6f2c66be37f4b7a", ("TG11A", "TG11B")),
    "a15p1f3": ("f0e8150e8b3450998a6a717244b82e2f60623e6dfa9912ae10703247b2b5ef7c", ("TC14", "TC11")),
    "a15p2f2": ("b5d04be1c93dba448267c298876b1e5b53db120853a8e9defad026de40ffe50b", ("TG22A",)),
}


def powers():
    for r in rows("minute.csv") + rows("dial.csv"):
        if r["method"] != "hour" or r["midnight"] >= "1975":
            continue
        t = datetime.fromisoformat(r["center"])
        d = abs(float(r["offset"]))
        if d in (3, 3.5, 4, 4.5):
            path = HERE / ".raw" / "clock" / f"{t:%Y-%j-%H}.mseed"
        else:
            path = HERE / ".raw" / ("drop" if d == 5 else "") / f"{t:%Y-%j}.mseed"
        if sha256(path.read_bytes()).hexdigest() != r["sha256"]:
            raise ValueError(f"{path.name} changed")
        if not path.stat().st_size:
            continue
        c = UTCDateTime(t)
        clip = read(str(path), format="MSEED").slice(c - 1800, c + 1800, nearest_sample=False)
        parts = list(regular_blocks(clip))
        if sum(len(delta) for delta, _ in parts) < 180:
            continue
        delta, valid = (np.vstack(v) for v in zip(*parts, strict=True))
        p = spectrum(delta, valid)
        high = HZ >= 10
        yield (
            r["midnight"],
            r["center"],
            24 * float(r["offset"]),
            p[BAND].sum() / p[high].sum(),
            p[BAND & AWAY].sum() / p[high & AWAY].sum(),
        )
    for r in rows("between_hours.csv"):
        if r["mid"]:
            yield (
                r["midnight"],
                r["center"],
                float(r["hours"]),
                float(r["mid"]) / float(r["high"]),
                float(r["mid_away"]) / float(r["high_away"]),
            )


def temperatures():
    for table, (digest, sensors) in TABLES.items():
        path = HERE / ".raw" / f"{table}_split.tab"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"{table} changed")
        raw = [r for r in rows(path) if int(r["flags"]) == 0]
        t = np.array([day(r["Time"]) for r in raw])
        order = np.argsort(t)
        for key in sensors:
            series = np.array([float(r[key]) for r in raw])
            yield key, t[order], series[order]


def near(t, series, center):
    a, b = np.searchsorted(t, [center - 0.125, center + 0.125])
    if b - a < 3 or t[b - 1] - t[a] < 0.125:
        return np.nan
    return np.median(series[a:b])


def fit(x, y, w):
    root = np.sqrt(w)
    return np.linalg.lstsq(x * root[:, None], y * root, rcond=None)[0]


def compare(sensor, test, matches):
    if test == "commands":
        matches = [r for r in matches if r[8]]
    sizes = Counter((r[0], r[2] > 0) for r in matches)
    group = [r for r in matches if min(sizes[r[0], side] for side in (True, False)) >= 3]
    dates = np.array([r[0] for r in group])
    years = np.array([int(d[:4]) for d in dates])
    w = np.array([0.5 / sizes[r[0], r[2] > 0] for r in group])
    offset = np.array([r[2] for r in group])
    days = np.array([day(r[1]) for r in group])
    age = days / 365.2422
    seasonal = np.column_stack((age, np.cos(age * 2 * np.pi), np.sin(age * 2 * np.pi)))
    slots = (offset[:, None] == np.unique(offset)).astype(float)
    x = np.column_stack((slots, seasonal))
    if test == "quadratic":
        x = np.column_stack((x, age**2))
    y = np.log([r[4 if test == "away" else 3] for r in group])
    prior, now, after = np.array([r[5:8] for r in group]).T
    predictors = np.column_stack((prior - now, now - after, now))
    if test == "within":
        # A linear age trend lies in the span of night and offset indicators.
        x = np.column_stack((slots[:, 1:], seasonal[:, 1:]))
        for date in np.unique(dates):
            k = dates == date
            for values in (x, y, predictors):
                values[k] -= np.average(values[k], axis=0, weights=w[k])
    outcome = y - x @ fit(x, y, w)
    for name, predictor in zip(("prior_drop", "next_drop", "temperature"), predictors.T, strict=True):
        residual = predictor - x @ fit(x, predictor, w)
        cov = np.dot(w * residual, outcome)
        beta = cov / np.dot(w * residual, residual)
        corr = cov / np.sqrt(np.dot(w * residual, residual) * np.dot(w * outcome, outcome))
        extended = np.column_stack((x, predictor))
        errors = []
        for matrix in (x, extended):
            diff = np.empty_like(y)
            for year in np.unique(years):
                k = years == year
                diff[k] = y[k] - matrix[k] @ fit(matrix[~k], y[~k], w[~k])
            errors.append(np.sqrt(np.average(diff**2, weights=w)))
        yield [
            sensor,
            test,
            name,
            len(np.unique(dates)),
            len(group),
            corr,
            beta,
            *errors,
            100 * (1 - errors[1] / errors[0]),
        ]


def main():
    hours = sorted(powers())
    events = {
        r["center"]: min(float(r["motor_distance_h"]), float(r["thermal_distance_h"])) > 12
        for r in rows("crossover_control_hours.csv")
    }
    details, summary = [], []
    for sensor, t, series in temperatures():
        paired = []
        for night, center, offset, ratio, away in hours:
            triple = [near(t, series, day(center) + d) for d in (-1, 0, 1)]
            if not np.isfinite(triple).all():
                continue
            distant = int(events[center]) if night < "1975" else ""
            record = [night, center, offset, ratio, away, *triple, distant]
            details.append([sensor, *record])
            if night < "1975":
                paired.append(record)
        for test in ("main", "within", "quadratic", "commands", "away"):
            summary.extend(compare(sensor, test, paired))
    save(
        "thermal_band_hours.csv",
        "sensor midnight center hours ratio away_ratio prior_k now_k next_k outside12",
        details,
    )
    save(
        "thermal_band.csv",
        "sensor sample predictor nights hours partial_r log_per_k base_rmse extended_rmse reduction_pct",
        summary,
    )


if __name__ == "__main__":
    main()
