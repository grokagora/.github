"""Measure the S14 and S16 controls for the same nominal hours as S15."""

from concurrent.futures import ThreadPoolExecutor
from functools import partial

import numpy as np
from between_range import contrasts
from between_read import measure
from between_score import DATES, eligible, read_tables
from clock_io import day, rows, save
from crossover import YEAR, block_indices

SITES = ("S14", "S15", "S16")
FIELDS = "station midnight hours center blocks clean score regular mid high mid_away high_away outside_cold sha256"


def compare(rows_by_site):
    t, _, _ = read_tables()
    dates = [r["center"] for r in rows("between_hours.csv")]
    by_id = {(r["station"], r["center"]): r for r in rows_by_site}
    if len(by_id) != 525:
        raise ValueError("Expected 175 distinct hours per station")

    def values(site, key):
        data = [by_id.get((site, d), {}).get(key) for d in dates]
        return np.array([float(v or "nan") for v in data]).reshape(t.shape)

    common = np.logical_and.reduce([np.isfinite(values(site, "mid")) for site in SITES])
    use, w = eligible(common, 2)
    x = np.cos((t[use] - day("1972-02-01")) * 2 * np.pi / YEAR)
    omissions = []
    for screen, mid, high in (
        ("all", "mid", "high"),
        ("away", "mid_away", "high_away"),
        ("cold_cut", "outside_cold", "high"),
    ):
        signals = {}
        for site in SITES:
            ratio = values(site, mid) / values(site, high)
            signals[site] = np.where(w > 0, np.log(ratio[use]), 0)
        signals["vs_mean"] = signals["S15"] - (signals["S14"] + signals["S16"]) / 2
        for other in ("S14", "S16"):
            signals["vs_" + other] = signals["S15"] - signals[other]
        if screen == "all":
            for date in DATES[use]:
                retain = DATES[use] != date
                estimates = [contrasts(x[retain], v[retain], w[retain]) for v in signals.values()]
                omissions.append([date, *estimates])
            save("between_sites_drop.csv", "omitted_midnight " + " ".join(signals), omissions)
        for year in ("none", "1975", "1976", "1977"):
            keep = ~np.char.startswith(DATES[use], year)
            xx, ww = x[keep], w[keep]
            draw = block_indices(len(xx))
            for name, y in signals.items():
                yy = y[keep]
                fit = contrasts(xx, yy, ww)
                low, high = np.quantile(contrasts(xx[draw], yy[draw], ww[draw]), [0.025, 0.975])
                yield [screen, year, name, len(xx), (ww > 0).sum(), fit, low, high]


def matched():
    dates = {r["midnight"] for r in rows("between_ratio.csv")}
    targets = [r for r in rows("between_hours.csv") if r["midnight"] in dates and r["mid"]]
    result = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        for site in SITES:
            for row, obs in zip(
                targets, pool.map(partial(measure, station=site, cold_check=True), targets), strict=True
            ):
                if site == "S15" and obs[-1] != row["sha256"]:
                    raise ValueError(row["center"])
                result.append([site, *obs])
    save("between_sites_hours.csv", FIELDS, result)


if __name__ == "__main__":
    matched()
    save(
        "between_sites.csv",
        "screen omitted_year comparison nights hours ratio_pct low high",
        compare(rows("between_sites_hours.csv")),
    )
