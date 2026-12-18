"""Sensitivity of the fitted phase to omitted years, trend and timing-noise assumptions."""

import csv

import numpy as np
from thermal_history import HERE, YEAR, corr, day, rows

mid = {r["utc"]: np.log(float(r["median_rms"])) for r in rows("midnights.csv")}
data = [r for r in rows(HERE / "illumination.csv") if r["station"] == "S15" and r["period"] == "before"]
year = np.array([int(r["utc"][:4]) for r in data])
t = np.array([day(r["utc"]) for r in data])
y = np.array([mid[r["utc"]] for r in data])
x = np.array([float(r["sun_h"]) + float(r["delta_h"]) for r in data])
o = np.array([float(r["sun_h"]) for r in data])
phase = t * 2 * np.pi / YEAR
base = np.column_stack([np.ones(len(t)), t / YEAR, np.cos(phase), np.sin(phase)])
models = {
    "linear": base,
    "zero": base[:, [0, 2, 3]],
    "years": np.column_stack([year[:, None] == np.unique(year), base[:, -2:]]),
    "quadratic": np.column_stack([base[:, :2], (t / YEAR) ** 2, base[:, -2:]]),
}
months = np.column_stack([x, y])


def date(z):
    return np.arctan2(z[-1], z[-2]) * YEAR / (2 * np.pi)


def compare(z, m):
    b = np.linalg.lstsq(z[m], months[m], rcond=None)[0]
    px, py = date(b)
    r = months[m] - z[m] @ b
    return [int(sum(m)), *np.round([px, py, py - px, corr(*r.T)], 5)]


all_dates = np.ones(len(t), dtype=bool)
with (HERE / "uncertainty.csv").open("w") as fp:
    w = csv.writer(fp, lineterminator="\n")
    w.writerow(
        ["fit", "nights", "modeled_sun_peak_day0", "sensor_peak_day0", "difference_d", "residual_r"]
    )
    for name, z in models.items():
        w.writerow([name, *compare(z, all_dates)])
    for yr in np.unique(year):
        w.writerow([f"omit_{yr}", *compare(base, year != yr)])
    w.writerow(["omit_shadow", *compare(base, x == o)])

# The Sun series is deterministic. Resample only the seismometer residuals, in
# circular blocks, while holding the observation dates and fitted trend fixed.
b = np.linalg.lstsq(base, months, rcond=None)[0]
model = base @ b
resid = y - model[:, 1]
rng = np.random.default_rng(501976)
with (HERE / "resampling.csv").open("w") as fp:
    w = csv.writer(fp, lineterminator="\n")
    w.writerow(
        ["block_n", "draw_n", "sensor_q025", "sensor_q5", "sensor_q50", "sensor_q95", "sensor_q975"]
    )
    for k in (1, 3, 6, 12):
        n = 20000
        starts = rng.integers(len(y), size=(n, 1 + (len(y) - 1) // k))
        ix = (starts[:, :, None] + np.arange(k)).reshape(n, -1)[:, : len(y)] % len(y)
        draws = date(np.linalg.pinv(base) @ (model[:, 1] + resid[ix]).T)
        w.writerow([k, n, *np.round(np.quantile(draws, [0.025, 0.05, 0.5, 0.95, 0.975]), 5)])
