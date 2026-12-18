"""Apply the early Hadley lag weights to all three stations without refitting."""

import argparse
from datetime import datetime, timedelta

import numpy as np
from heat import EPOCH, YEAR
from raw import fetch
from readout import compare, products
from receivers import HERE, read, save
from spectrum import blocks
from transfer import OFFSETS, SITES


def align(site):
    holes = {"S14": [0, 27], "S15": [0, 11, 22, 27], "S16": [0, 22, 27]}

    def pairs(site):
        samples = np.ones(32, bool)
        samples[holes[site]] = False
        return samples & np.roll(samples, -1)

    original, shared = pairs(site), pairs("S15")
    return {np.roll(original, k).tobytes(): np.roll(shared, k) for k in range(32)}


def measure(row, weights):
    site, origin, offset = row["station"], row["utc"], int(row["offset_d"])
    dt = datetime.fromisoformat(origin) + timedelta(days=offset)
    head = [origin, site, offset, dt.isoformat()]
    if int(row["blocks"]) < 1080:
        return [*head, "", *([""] * 8)]
    d, mask = blocks(fetch(dt, site), row, site)
    valid = abs(d).max(axis=1) <= 8
    n = int(valid.sum())
    if n < 1080:
        return [*head, n, *([""] * 8)]
    d, mask = d[valid, :512], mask[valid, :512]
    phases = align(site)
    common = np.tile(np.array([phases[m.tobytes()] for m in mask[:, :32]]), (1, 16))
    values = []
    for keep in (mask, common):
        if np.any(keep & ~mask):
            raise ValueError(f"Check frame layout at {site}")
        y = products(d * keep, keep)
        power, lag = y[:, 0], y[:, 2:] @ weights
        ok = power > 0
        if ok.sum() < 1080:
            raise ValueError(f"Too few nonconstant blocks at {site} {origin}")
        values.extend(
            [
                *np.round([np.median(power), np.median(lag), np.median(lag[ok] / power[ok])], 9),
                int((~ok).sum()),
            ]
        )
    return [*head, n, *values]


def fit(rows, mode):
    by_date = {}
    for day, site, offset, center, n, *values in rows:
        if n and n >= 1080:
            by_date.setdefault(day, {})[site, offset] = [
                center,
                *(values[:3] if mode == "native" else values[4:7]),
            ]
    eligible = [day for day, data in by_date.items() if len(data) == 9]
    for label, days in [("all", eligible), ("later", [d for d in eligible if d >= "1975"])]:
        for site in SITES:
            for offset in OFFSETS:
                selected = [by_date[d][site, offset] for d in days]
                t = np.array(
                    [
                        (datetime.fromisoformat(r[0]) - EPOCH).total_seconds() / (86400 * YEAR)
                        for r in selected
                    ]
                )
                y = np.array([r[1:] for r in selected])
                x = np.cos(t * 2 * np.pi)
                delta, r = compare(x, y)
                drift = (
                    2 * np.linalg.lstsq(np.column_stack([np.ones(len(t)), x, t]), y, rcond=None)[0][1]
                )
                years = np.array([day[:4] for day in days])
                leave = []
                for year in np.unique(years):
                    keep = years != year
                    leave.append(2 * np.polyfit(x[keep], y[keep, 1], 1)[0])
                # Median of pairwise slopes, excluding ties in the calendar predictor.
                i, j = np.triu_indices(len(t), 1)
                distinct = x[i] != x[j]
                slope = 2 * np.median(
                    (y[i[distinct], 1] - y[j[distinct], 1]) / (x[i[distinct]] - x[j[distinct]])
                )
                keep = np.array([not d.startswith("1977-09-12") for d in days])
                without = 2 * np.polyfit(x[keep], y[keep, 1], 1)[0]
                yield [
                    mode,
                    label,
                    site,
                    offset,
                    len(t),
                    *delta,
                    *r,
                    *np.round([*drift, min(leave), max(leave), slope, without], 8),
                ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    weights = np.array(
        [
            float(r["weight"])
            for r in read(HERE / "readout_lags.csv")
            if r["weight"] and r["period"] == "before" and r["limit"] == "8"
        ]
    )
    if len(weights) != 14 or abs(np.linalg.norm(weights) - 1) > 1e-6:
        raise ValueError("Check lag profile")
    rows = [measure(row, weights) for row in read(HERE / "transfer.csv")]
    save(
        "lag_sites.csv",
        ["utc", "station", "offset", "center", "regular", "power", "lag", "ratio", "zero", "common_power", "common_lag", "common_ratio", "common_zero"],
        rows,
        check,
    )
    save(
        "lag_scores.csv",
        ["mode", "period", "station", "offset", "n", "power", "lag", "ratio", "r_power", "r_lag", "r_ratio", "drift_power", "drift_lag", "drift_ratio", "lag_min", "lag_max", "robust_lag", "omit_last"],
        (r for mode in ("native", "common") for r in fit(rows, mode)),
        check,
    )
