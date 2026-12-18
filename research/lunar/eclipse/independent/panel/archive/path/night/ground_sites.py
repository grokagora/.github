"""Check whether other sites share Hadley's departures from the annual fit."""

import numpy as np
from clock_io import day, rows, save
from crossover import YEAR


def tables():
    raw = rows("between_sites_hours.csv")
    dates = {r["omitted_midnight"] for r in rows("between_sites_drop.csv")}
    obs = {(r["station"], r["center"]): r for r in raw if r["midnight"] in dates and r["mid"]}
    sites = ("S15", "S14", "S16")
    shared = set.intersection(*[{t for name, t in obs if name == s} for s in sites])
    return [[obs[s, t] for s in sites] for t in sorted(shared)]


def fits(sample, data):
    ids = np.array([v[0]["midnight"] for v in data])
    offsets = np.array([int(v[0]["hours"]) for v in data])
    t = np.array([(day(v[0]["center"]) - day("1972-02-01")) / YEAR for v in data])
    time = offsets[:, None] == np.unique(offsets)
    years = np.array([x[:4] for x in ids])
    group = ids[:, None] == np.unique(ids)
    w = 0.5 / np.sum((ids[:, None] == ids) & (np.sign(offsets[:, None]) == np.sign(offsets)), axis=1)
    if not np.allclose(group.T @ w, 1):
        raise ValueError("Missing side")
    annual = np.column_stack([time, np.cos(2 * np.pi * t), np.sin(2 * np.pi * t)])
    bands = {
        k: np.log([[float(r[k]) for r in v] for v in data])
        for k in ("mid", "mid_away", "outside_cold", "high", "high_away")
    }
    bands["ratio"] = bands["mid"] - bands["high"]
    for key, design in (
        ("annual", annual),
        ("drift", np.column_stack([annual, t])),
        ("years", np.column_stack([annual, years[:, None] == np.unique(years)])),
        ("within", np.column_stack([time, group])),
    ):
        for band, y in bands.items():
            root = np.sqrt(w[:, None])
            beta = np.linalg.lstsq(root * design, root * y, rcond=None)[0]
            z = y - design @ beta
            for scale, values in (("hour", root * z), ("night", group.T @ (w[:, None] * z))):
                if scale == "night" and key == "within":
                    continue
                m = values.T @ values
                r = m / np.sqrt(np.outer(m.diagonal(), m.diagonal()))
                yield [sample, key, scale, band, group.shape[1], len(t), r[0, 1], r[0, 2], r[1, 2]]


if __name__ == "__main__":
    data = tables()
    out = list(fits("all", data))
    out.extend(fits("no_cold", [v for v in data if not v[0]["midnight"].startswith("1977-09-12")]))
    save("ground_sites.csv", "sample model scale band nights hours s15_s14 s15_s16 s14_s16", out)
