"""Compare the two sites after removing signed offsets. Keep nights as the units."""

import numpy as np
from clock_io import day, rows, save
from crossover import YEAR

FIELDS = ["hadley", "arrival", "ratio", "near", "far", "shift"]


def residuals(x, design):
    return x - design @ np.linalg.lstsq(design, x, rcond=None)[0]


def correlations(x):
    return np.corrcoef(x.T)[0, 1:]


def compare(hours):
    ids = np.array([r["midnight"] for r in hours])
    offsets = np.array([int(r["hours"]) for r in hours])
    time = offsets[:, None] == np.unique(offsets)
    dates = np.unique(ids)
    group = ids[:, None] == dates
    log = np.log([[float(r[k]) for k in FIELDS] for r in hours])
    centered = residuals(log, time)
    means = (group.T @ centered) / group.sum(axis=0)[:, None]
    days = np.array([day(d) - day("1972-02-01") for d in dates])
    feb = np.cos(2 * np.pi * days / YEAR)
    trend = np.column_stack([np.ones(len(days)), days / YEAR, feb])
    stats = [
        ["nights", *correlations(means)],
        ["detrended", *correlations(residuals(means, trend))],
        ["within", *correlations(centered - means[np.searchsorted(dates, ids)])],
        ["joint", *correlations(residuals(log, np.column_stack([time, group])))],
    ]
    for i, d in enumerate(dates):
        stats.append(["fixed_" + d, *correlations(np.delete(means, i, axis=0))])
        use = ids != d
        adj = residuals(log[use], time[use])
        kept = np.delete(group[use], i, axis=1)
        stats.append(["refit_" + d, *correlations((kept.T @ adj) / kept.sum(axis=0)[:, None])])
    return [[d, count, *values] for d, count, values in zip(dates, group.sum(axis=0), means)], stats


def main():
    nights, stats = compare([r for r in rows("ground_hours.csv") if r["arrival"]])
    save("ground_nights.csv", "midnight hours " + " ".join(FIELDS), nights)
    save("ground_compare.csv", "comparison " + " ".join(FIELDS[1:]), stats)


if __name__ == "__main__":
    main()
