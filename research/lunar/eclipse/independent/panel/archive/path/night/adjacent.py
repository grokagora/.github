"""Ask where the solar dose and calendar differ in their forecasts."""

from pathlib import Path

import numpy as np
from clock_io import HERE, data, day, night, rows, save, utc

t = np.array([day(d) for d in utc])
y = np.log([float(r["median_rms"]) for r in data])
angle = (t - 31) * 2 * np.pi / night.YEAR
calendar = np.cos(angle)
doses = rows(HERE / "illumination.csv")


def dose(period, shadow=True):
    match = {
        r["utc"]: float(r["sun_h"]) + float(r["delta_h"]) * shadow
        for r in doses
        if r["station"] == "S15" and r["period"] == period
    }
    return np.array([match[d] for d in utc])


prior = dose("before")
open_sun = dose("before", False)
future = dose("after")
later = utc >= "1975"


def predictions(x, z, fit):
    design = np.column_stack([np.ones(len(z)), x])
    return design @ np.linalg.lstsq(design[fit], z[fit], rcond=None)[0]


def metrics(z, m, mods):
    for name, p in mods.items():
        d = np.abs(p[m] - z[m])
        c = np.abs(mods["calendar"][m] - z[m])
        yield [
            name,
            m.sum(),
            np.sqrt(np.mean(d**2)),
            np.mean(d),
            np.sum(d < c),
            np.sum(p[m] * z[m] > 0),
            np.corrcoef(z[m], p[m])[0, 1] if np.ptp(p[m]) > 1e-10 else "",
        ]


def adjacent():
    results = []
    details = []
    for gap in (1, 2, 3):

        def diff(x, gap=gap):
            return x[gap:] - x[:-gap]

        z = diff(y)
        fit = ~later[gap:]
        test = later[:-gap]
        models = {"constant": np.full(len(z), z[fit].mean())}
        for name, x in [
            ("calendar", calendar),
            ("prior", prior),
            ("unshadowed", open_sun),
            ("next", future),
        ]:
            models[name] = predictions(diff(x), z, fit)
        for tag, mask in [
            ("all", test),
            ("opposite", test & (models["calendar"] * models["prior"] < 0)),
        ]:
            if mask.sum():
                results.extend([gap, tag, *r] for r in metrics(z, mask, models))
        for i in np.flatnonzero(test):
            details.append([gap, utc[i], utc[i + gap], z[i], *(p[i] for p in models.values())])
    save(
        "pairs.csv",
        "gap from_utc to_utc d_log_rms constant calendar prior unshadowed next",
        details,
    )
    save(
        "pair_scores.csv",
        "gap subset model n rmse mae beat_calendar direction_right correlation",
        results,
    )


def windows(time, signal, c):
    out = []
    for center in c:
        selected = np.abs(time - center) < 0.5
        out.append(np.median(signal[selected]) if selected.sum() >= 24 else np.nan)
    return np.array(out)


def darkness():
    records, events = night.load(Path("../../../../../"))
    time, v = np.array(records[15]).T
    clear = np.min(abs(np.floor(time[:, None]) - events), axis=1) > 1
    time = time[clear] + 1 / 96
    v = v[clear] * np.log(10)
    dates = rows("twilight.csv")
    logs, results = [], []
    for clock in ("midnight", "last_local"):
        origin = {
            r["midnight"]: day(r[clock]) + (29.530588 / 4 if clock != "midnight" else 0) for r in dates
        }
        c = np.array([origin.get(d, np.nan) for d in utc])
        for offset in (3, 5):
            a = windows(time, v, c - offset)
            b = windows(time, v, c + offset)
            z = b - a
            valid = np.isfinite(z)
            train = valid & ~later
            test = valid & later
            phase = (c - 31) * 2 * np.pi / night.YEAR
            dt = offset * 2 * np.pi / night.YEAR
            cal = np.cos(phase + dt) - np.cos(phase - dt)
            mods = {"constant": np.full(len(z), z[train].mean())}
            for name, x in [
                ("calendar", cal),
                ("prior", prior),
                ("next", future),
                ("free", np.column_stack([np.cos(phase), np.sin(phase)])),
            ]:
                mods[name] = predictions(x, z, train)
            for name, mask in [("all", test), ("no_last", test & (utc != "1977-09-12T17:00:00"))]:
                results.extend([clock, offset, name, train.sum(), *r] for r in metrics(z, mask, mods))
            for i in np.flatnonzero(valid):
                logs.append(
                    [
                        clock,
                        offset,
                        utc[i],
                        int(test[i]),
                        a[i],
                        b[i],
                        z[i],
                        *(p[i] for p in mods.values()),
                    ]
                )
    save(
        "darkness.csv",
        "clock offset midnight_utc test early late d_log_rms constant calendar prior next free",
        logs,
    )
    save(
        "darkness_scores.csv",
        "clock offset subset train model n rmse mae beat_calendar direction_right correlation",
        results,
    )


if __name__ == "__main__":
    adjacent()
    darkness()
