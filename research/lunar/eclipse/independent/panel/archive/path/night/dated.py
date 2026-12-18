"""Check whether mission drift can account for the within-baseline comparison."""

import csv
from datetime import datetime
from pathlib import Path

import numpy as np


def fit(rows, width):
    t = np.array(
        [
            (datetime.fromisoformat(r["midnight"]) - datetime(1972, 2, 1)).total_seconds()
            / (86400 * 365.2422)
            for r in rows
        ]
    )
    x, z, y = np.array([[float(r[k]) for k in ("feb", "odd_mean", "even_rms")] for r in rows]).T
    bins = np.floor(z / width)
    data = np.column_stack((x, np.log(y), t))
    for group in np.unique(bins):
        selected = bins == group
        data[selected] -= data[selected].mean(axis=0)
    slope = np.linalg.lstsq(data[:, [0, 2]], data[:, 1], rcond=None)[0][0]
    return 100 * np.expm1(2 * slope)


if __name__ == "__main__":
    home = Path(__file__).parent
    with (home / "offset_days.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    annual = [str(y) for y in range(1971, 1978)]
    with (home / "dated.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["offset_d", "width", "omit_year", "n", "feb_pct"])
        for offset in ("0", "-2", "-1", "1", "2"):
            for width in (0.1, 0.2, 0.3, 0.5, 1.0):
                for year in ["all", *annual]:
                    r = [
                        d for d in rows if d["offset_d"] == offset and not d["midnight"].startswith(year)
                    ]
                    out.writerow(
                        [offset, width, "" if year == "all" else year, len(r), round(fit(r, width), 6)]
                    )
