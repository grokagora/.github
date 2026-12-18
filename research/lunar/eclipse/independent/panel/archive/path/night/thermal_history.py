"""Compare the noon before and after each available Apollo 15 midnight on common dates."""

import csv
import hashlib
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
HALF = 29.530588 / 2
YEAR = 365.2422
TABLES = {
    "a15p1f3": "f0e8150e8b3450998a6a717244b82e2f60623e6dfa9912ae10703247b2b5ef7c",
    "a15p2f3": "3793c59ef786e411781d11676426030edf6f824b5c94cc49c88e7824cb8dff01",
}


def rows(path):
    with open(path) as fp:
        return list(csv.DictReader(fp))


def day(utc):
    return (datetime.fromisoformat(utc.removesuffix("Z")) - datetime(1972, 1, 1)).total_seconds() / 86400


def data(probe):
    name = f"a15p{probe}f3"
    path = Path(f".raw/{name}_split.tab")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == TABLES[name]
    return np.array(
        [
            [day(r["Time"]), float(r[f"TC{probe}1"]), float(r["TREF"])]
            for r in rows(path)
            if not int(r["flags"])
        ]
    ).T


def med(t, x, c, radius):
    take = (t >= c - radius) & (t < c + radius)
    if take.sum() < 12 * radius or np.ptp(t[take]) < radius:
        return np.nan
    return np.median(x[take])


def fit(t, x):
    time = (t - t.mean()) / YEAR
    phi = t * 2 * np.pi / YEAR
    z = np.column_stack([np.ones(len(t)), time, np.cos(phi), np.sin(phi)])
    beta = np.linalg.lstsq(z, x, rcond=None)[0]
    peak = np.arctan2(beta[3], beta[2]) * YEAR / (2 * np.pi)
    return peak, np.hypot(*beta[2:]), x - z @ beta


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def main():
    midnights = rows("midnights.csv")[1:]
    eclipse = np.array([day(r["full_moon_ut"]) for r in rows("../../../../../moons.csv") if r["kind"]])
    e = np.array([day(r["utc"]) for r in midnights])
    y = np.log([float(r["median_rms"]) for r in midnights])
    clear = (np.abs(np.abs(e[:, None] - eclipse) - HALF) > 2).all(axis=1)
    records, scores = [], []
    for probe in (1, 2):
        t, cable, plate = data(probe)
        for label, x in [(f"TC{probe}1", cable), (f"TREF_{probe}", plate)]:
            before, after, left, right = proxy = np.array(
                [
                    [med(t, x, a + d, w) for a in e]
                    for d, w in [(-HALF, 2), (HALF, 2), (-2, 0.5), (2, 0.5)]
                ]
            )
            for i, rec in enumerate(midnights):
                if np.isfinite(proxy[:, i]).any():
                    records.append(
                        [
                            label,
                            rec["utc"],
                            int(clear[i]),
                            rec["median_rms"],
                            *np.round(proxy[:, i], 5),
                        ]
                    )
            complete = np.isfinite(before + after)
            for tag, valid in [
                ("all", complete),
                ("no_eclipse", complete & clear),
                ("cooling", np.isfinite(left + right)),
            ]:
                features = (
                    {"previous": before, "next": after}
                    if tag != "cooling"
                    else {"4_day_drop": left - right}
                )
                sy, _, resid = fit(e[valid], y[valid])
                for name, xx in features.items():
                    xpeak, xamp, other = fit(e[valid], xx[valid])
                    r = corr(y[valid], xx[valid])
                    rr = corr(resid, other)
                    cf = corr(xx[valid], np.cos(2 * np.pi * (e[valid] - 31) / YEAR))
                    scores.append(
                        [
                            label,
                            tag,
                            name,
                            int(valid.sum()),
                            *np.round([sy, xpeak, xamp, cf, r, rr], 5),
                        ]
                    )
    for name, fields, out in [
        (
            "thermal_history",
            "sensor utc clear median_rms preceding_noon_k following_noon_k before_midnight_k after_midnight_k",
            records,
        ),
        (
            "thermal_results",
            "sensor subset proxy n seismic_peak_day0 thermal_peak_day0 amp_K feb_r direct_r residual_r",
            scores,
        ),
    ]:
        with (HERE / f"{name}.csv").open("w") as fp:
            w = csv.writer(fp, lineterminator="\n")
            w.writerow(fields.split())
            w.writerows(out)


if __name__ == "__main__":
    main()
