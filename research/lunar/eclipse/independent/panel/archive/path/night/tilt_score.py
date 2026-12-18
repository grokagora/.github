"""Screen the tidal outputs for seasonality and association with frequency balance."""

from pathlib import Path

import numpy as np
from clock_io import day, rows, save

OUT = Path(__file__).resolve().parent


def residual(x, y):
    return y - x @ np.linalg.lstsq(x, y, rcond=None)[0]


def metrics(label, data):
    for difference in (False, True):
        group = [r for r in data if not difference or r["dx"]]
        days = np.array([(day(r["utc"]) - 31) / 365.2422 for r in group])
        phase = days * 2 * np.pi
        feb = np.cos(phase)
        temp = np.array([float(r["temp"]) for r in group])
        y = np.log([float(r["ratio"]) for r in group])
        base = np.column_stack([np.ones(len(days)), days])
        if difference:
            delta = np.array([float(r["dtemp"]) for r in group])
            if np.std(delta) > 0:
                base = np.column_stack([base, delta])
        adjusted = np.column_stack([base, temp])
        seasonal = np.column_stack([adjusted, np.sin(phase), feb])
        outcome = residual(seasonal, y)
        for key in ("dx", "dy") if difference else ("x", "y"):
            v = np.array([float(r[key]) for r in group])
            rt = np.corrcoef(residual(base, temp), residual(base, v))[0, 1]
            rf = np.corrcoef(residual(adjusted, feb), residual(adjusted, v))[0, 1]
            ry = np.corrcoef(residual(seasonal, v), outcome)[0, 1]
            contrast = 2 * np.linalg.lstsq(seasonal, v, rcond=None)[0][-1]
            before = 2 * np.linalg.lstsq(seasonal, y, rcond=None)[0][-1]
            after = 2 * np.linalg.lstsq(np.column_stack([seasonal, v]), y, rcond=None)[0][-2]
            yield [
                label,
                key,
                len(group),
                rt,
                rf,
                contrast,
                ry,
                100 * np.expm1(before),
                100 * np.expm1(after),
            ]


if __name__ == "__main__":
    data = rows(OUT / "tilt.csv")
    clean = [
        r
        for r in data
        if r["auto"] == "True"
        and all(0 < float(r[k]) < 1023 for k in ("x", "y"))
        and 500 <= float(r["temp"]) <= 560
    ]
    results = []
    for h in (12, 24, 48):
        keep = [r for r in clean if float(r["command_h"]) > h]
        results.extend(metrics(f"far{h}", keep))
        if h == 12:
            results.extend(metrics("from1972", [r for r in keep if r["utc"] >= "1972"]))
    save(
        OUT / "tilt_scores.csv",
        "sample measure nights temperature_r feb_r feb_difference ratio_r base_pct plus_axis_pct",
        results,
    )
