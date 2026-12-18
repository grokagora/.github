"""Check whether dates alone explain the improvement after the 24-hour exclusion."""

import numpy as np
from between_score import DATES, eligible, forecasts, frequency, read_tables
from clock_io import save
from crossover_control import HEATER, MOTORS, distances, receipts


def selection():
    t, models, data = read_tables()
    dist = distances(receipts(), HEATER | MOTORS, t)
    usable = np.isfinite(data["score"])
    selected, _ = eligible(usable & (dist > 24), 2)
    all_nights, _ = eligible(usable, 2)
    masks = {
        "main": usable,
        "24h": usable & (dist > 24),
        "restored": usable & selected[:, None],
        "other": usable & ~selected[:, None],
    }
    for year in ("1975", "1976", "1977"):
        here = np.char.startswith(DATES, year)[:, None]
        masks[year] = usable & here
        masks["omit_" + year] = usable & ~here
    for name, mask in masks.items():
        by_side = [
            row
            for kind, row in forecasts(name, mask, 2, models, data["score"])
            if kind == "summary" and row[1:3] == ["pooled", "flat"]
        ]
        (comparison,) = by_side
        band = [row[-1] for row in frequency(name, mask, 2, t, data) if row[1] == "all"]
        yield [name, *comparison[3:8], *band]

    # Reuse the original thresholds and weighting for all leave-one-night checks.
    for i in np.flatnonzero(all_nights):
        mask = usable.copy()
        mask[i] = False
        band = [row[-1] for row in frequency("omit", mask, 2, t, data) if row[1] == "all"]
        yield [f"omit_{DATES[i][:10]}", "", "", "", "", "", *band]


if __name__ == "__main__":
    save(
        "between_selection.csv",
        "sample nights hours annual_rmse flat_rmse wins mid_pct high_pct ratio_pct",
        selection(),
    )
