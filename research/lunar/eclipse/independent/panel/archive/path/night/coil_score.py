"""Compare 3–8 Hz calibration log power and ambient power on the same lunar nights."""

from collections import defaultdict

import numpy as np
from clock_io import rows, save


def agreement(label, pairs):
    a, b = np.array([v[1:] for v in pairs]).T
    years = np.array([date[:4] for date, _, _ in pairs])
    raw = np.corrcoef(a, b)[0, 1]
    difference = np.median(abs(a - b))
    for year in np.unique(years):
        subset = years == year
        a[subset] -= a[subset].mean()
        b[subset] -= b[subset].mean()
    return [label, len(pairs), raw, np.corrcoef(a, b)[0, 1], difference]


def scores(label, sample, yearly, bootstrap=False):
    dates, counts, x, bg, step = zip(*sample, strict=True)
    years = np.array([d[:4] for d in dates])
    values = np.column_stack((x, bg, step, np.subtract(bg, step)))
    groups = [np.flatnonzero(years == y) for y in np.unique(years)]
    if not yearly:
        groups = [np.arange(len(years))]
    rng = np.random.default_rng(15065)
    runs = 10000 if bootstrap else 0
    numerator = np.zeros((runs + 1, 3))
    denominator = np.zeros(runs + 1)
    for indices in groups:
        take = np.vstack((indices, rng.choice(indices, (runs, len(indices)))))
        v = values[take]
        v -= v.mean(axis=1, keepdims=True)
        numerator += np.sum(v[:, :, :1] * v[:, :, 1:], axis=1)
        denominator += np.sum(v[:, :, 0] ** 2, axis=1)
    if denominator[0] <= 0:
        raise ValueError(f"No February contrast available for {label}")
    pct = 100 * np.expm1(2 * numerator / denominator[:, None])
    bounds = [""] * 6
    if bootstrap:
        bounds = np.quantile(pct[1:], [0.025, 0.975], axis=0).T.ravel()
    return [label, int(yearly), len(sample), sum(counts), *pct[0], *bounds]


def nightly(groups, background, label):
    for date, pairs in sorted(groups.items()):
        if label == "near72":
            pairs = [p for p in pairs if abs(float(p["dt_h"])) <= 72]
        if label == "early":
            pairs = [p for p in pairs if float(p["dt_h"]) < 0]
        if label == "late":
            pairs = [p for p in pairs if float(p["dt_h"]) > 0]
        if label == "strict5":
            pairs = [p for p in pairs if abs(float(p["peak1"]) + float(p["peak2"])) <= 5]
        if len(pairs) < (4 if label in ("four", "odd", "even") else 1):
            continue
        if label in ("odd", "even"):
            pairs = pairs[int(label == "even") :: 2]
        method = label if label in ("linear", "pchip") else "cubic"
        a, b = np.array([[float(r[method + k]) for k in ("1", "2")] for r in pairs]).T
        up = np.array([float(r["peak1"]) > 0 for r in pairs])
        response = {
            "first": a,
            "second": b,
            "positive": np.where(up, a, b),
            "negative": np.where(up, b, a),
        }.get(label, (a + b) / 2)
        source = background[date]
        yield [
            date,
            len(pairs),
            float(source["feb_cos"]),
            np.log(float(source["mid"])),
            np.median(response),
        ]


def main():
    background = {r["utc"]: r for r in rows("power_dates.csv") if r["screen"] == "all"}
    groups = defaultdict(list)
    for row in rows("coil_steps.csv"):
        if row["status"] == "ok":
            groups[row["midnight"]].append(row)
    for pairs in groups.values():
        pairs.sort(key=lambda r: r["first"])
    labels = (
        "main",
        "near72",
        "first",
        "second",
        "positive",
        "negative",
        "four",
        "odd",
        "even",
        "linear",
        "pchip",
        "strict5",
        "early",
        "late",
    )
    by_label = {key: list(nightly(groups, background, key)) for key in labels}
    records = [[k, *r] for k, series in by_label.items() for r in series]
    primary = by_label["main"]
    fits = [scores(k, series, True, k == "main") for k, series in by_label.items()]
    fits.append(scores("intercept", primary, False))
    for year in sorted({r[0][:4] for r in primary}):
        fits.append(scores(year, [r for r in primary if r[0][:4] == year], False))
        fits.append(scores(f"omit_{year}", [r for r in primary if r[0][:4] != year], True))
    fits.append(scores("earlier", [r for r in primary if r[0] < "1975"], True))
    fits.append(scores("later", [r for r in primary if r[0] >= "1975"], True))
    checks = []
    for method in ("cubic", "linear", "pchip"):
        data = [
            [d, float(p[method + "1"]), float(p[method + "2"])]
            for d, group in groups.items()
            for p in group
        ]
        checks.append(agreement(method, data))
    odd_even = []
    for odd, even in zip(by_label["odd"], by_label["even"], strict=True):
        if odd[0] != even[0]:
            raise ValueError("Unmatched nights")
        odd_even.append([odd[0], odd[-1], even[-1]])
    checks.append(agreement("odd_even", odd_even))
    save("coil_nights.csv", "sample midnight pairs feb_cos log_background log_step", records)
    save(
        "coil_scores.csv",
        "sample year_means nights pairs ambient_pct coil_pct residual_pct "
        "ambient_lo ambient_hi coil_lo coil_hi residual_lo residual_hi",
        fits,
    )
    save("coil_repeat.csv", "method n r within_year_r median_abs_log_difference", checks)


if __name__ == "__main__":
    main()
