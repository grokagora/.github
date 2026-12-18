"""Look for signed eclipse departures from the annual season with flat-site dose."""

import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from thermal_history import HALF, HERE, YEAR, corr, day, fit, rows

GEOMETRY = Path("../../../../../geometry")
sys.path.insert(0, str(GEOMETRY))
import eclipse


def sun(days):
    epochs = [eclipse.et(datetime(1972, 1, 1) + timedelta(days=float(d))) for d in days]
    s = eclipse.spice.spkpos("SUN", epochs, "MOON_ME_DE440_ME421", "LT+S", "MOON")[0]
    return s


def flux(station, s):
    lat, lon = np.radians(eclipse.SITES[station][:2])
    u = np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    r = np.linalg.norm(s, axis=1)
    return np.maximum(0, (s @ u) / r) * (149597870.7 / r) ** 2


def err(t, y, year, *cols):
    z = np.column_stack([np.ones(len(t)), t / YEAR, *cols])
    res = np.empty(len(y))
    for k in np.unique(year):
        m = year != k
        res[~m] = y[~m] - z[~m] @ np.linalg.lstsq(z[m], y[m], rcond=None)[0]
    return np.sqrt(np.mean(res**2))


def main():
    eclipse.kernels()
    grid = np.arange(-175, 2120, 1 / 48)
    vector = sun(grid)
    events = rows(GEOMETRY / "curves.csv")
    records, scores = [], []
    for station in ["S15", "S14", "S16"]:
        obs = [
            r
            for r in rows("simultaneous.csv")
            if r["station"] == station and r["rms"] and int(r["blocks"]) >= 1080
        ]
        stamps = [r["utc"] for r in obs]
        t = np.array([day(s) for s in stamps])
        year = np.array([int(s[:4]) for s in stamps])
        y = np.log([float(r["rms"]) for r in obs])
        intensity = flux(station, vector)
        e, f = np.array(
            [
                [day(r["utc"]), float(r["fraction"])]
                for r in events
                if r["station"] == station and float(r["fraction"]) > 0
            ]
        ).T
        loss = flux(station, sun(e)) * f
        residual = fit(t, y)[2]
        a = t * 2 * np.pi / YEAR
        for direction, name in [(-1, "before"), (1, "after")]:
            x, d = np.array(
                [
                    [
                        intensity[
                            (direction * (grid - c) > 0) & (direction * (grid - c) <= 2 * HALF)
                        ].sum()
                        / 2,
                        -loss[(direction * (e - c) > 0) & (direction * (e - c) <= 2 * HALF)].sum() / 60,
                    ]
                    for c in t
                ]
            ).T
            for stamp, energy, change, r in zip(stamps, x, d, residual, strict=True):
                records.append(
                    [station, name, stamp, *np.round([energy, change, change / energy * 100, r], 7)]
                )
            for label, field in [
                ("feb", np.cos(2 * np.pi * (t - 31) / YEAR)),
                ("open", x),
                ("shadow", x + d),
                ("delta", d),
            ]:
                peak, amp, other = fit(t, field)
                slope = np.linalg.lstsq(
                    np.column_stack((np.ones(len(t)), t / YEAR, field)), y, rcond=None
                )[0][-1]
                scores.append(
                    [
                        station,
                        name,
                        label,
                        len(t),
                        sum(d < 0),
                        *np.round(
                            [
                                min(d / x) * 100,
                                peak,
                                amp,
                                corr(y, field),
                                corr(residual, other) if label != "feb" else np.nan,
                                slope,
                                err(t, y, year, field),
                                err(t, y, year, np.cos(a), np.sin(a)),
                            ],
                            6,
                        ),
                    ]
                )
    for name, hdr, out in [
        ("illumination", "station period utc sun_h delta_h delta_pct residual_ln_rms", records),
        (
            "illumination_fit",
            "station period driver nights eclipses max_loss_pct peak_day0 amplitude raw_r residual_r slope cv_rmse annual_cv_rmse",
            scores,
        ),
    ]:
        with (HERE / f"{name}.csv").open("w") as fp:
            w = csv.writer(fp, lineterminator="\n")
            w.writerow(hdr.split())
            w.writerows([["" if str(v) == "nan" else v for v in row] for row in out])


if __name__ == "__main__":
    main()
