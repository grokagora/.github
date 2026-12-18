"""Measure fitted peak direction at fixed annual period before and after 1975."""

import csv

import numpy as np
from thermal_history import HERE, corr, day, fit, rows

mid = {r["utc"]: np.log(float(r["median_rms"])) for r in rows("midnights.csv")}
data = [r for r in rows(HERE / "illumination.csv") if r["station"] == "S15" and r["period"] == "before"]
ok = np.array([r["utc"] >= "1972-04-22" for r in data])
t = np.array([day(r["utc"]) for r in data])
early = np.array([r["utc"] < "1975" for r in data])
y = np.array([mid[r["utc"]] for r in data])
x = np.array([float(r["sun_h"]) + float(r["delta_h"]) for r in data])


def fits(a, b, mask):
    px, ax, rx = fit(t[mask], a[mask])
    py, ay, ry = fit(t[mask], b[mask])
    return [int(sum(mask)), *np.round([px, ax, py, ay, corr(a[mask], b[mask]), corr(rx, ry)], 5)]


with (HERE / "season.csv").open("w") as fp:
    w = csv.writer(fp, lineterminator="\n")
    w.writerow(
        [
            "sample",
            "nights",
            "prior_sun_peak_day0",
            "solar_amp_hours",
            "rms_peak_day0",
            "rms_log_amplitude",
            "r",
            "residual_r",
        ]
    )
    for name, m in [
        ("all", early | ~early),
        ("earlier", early),
        ("common_earlier", early & ok),
        ("later", ~early),
    ]:
        w.writerow([name, *fits(x, y, m)])
    for year in range(1971, 1978):
        mask = np.array([r["utc"][:4] == str(year) for r in data])
        if sum(mask) >= 9:
            w.writerow([year, *fits(x, y, mask)])
