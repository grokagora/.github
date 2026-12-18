"""Estimate repeatability from disjoint alternating segments of each matched hour."""

import numpy as np
from clock_io import rows, save
from ground_archive import directory, filenames, targets
from ground_compare import residuals
from ground_waves import DT, measure, paired


def halves():
    lookup = directory()
    hashes = {r["file"]: r["sha256"] for r in rows("ground_archive.csv")}
    accepted = {r["center"] for r in rows("ground_hours.csv") if r["arrival"]}
    for r in targets():
        if r["center"] not in accepted:
            continue
        data, run = paired(list(filenames(r["center"])), lookup, hashes)
        x = data[:, run * DT < 2]
        a, b = [measure(x[:, i::2])[2] for i in (0, 1)]
        yield [r["midnight"], r["hours"], r["center"], *a[2:7], *b[2:7]]


def main():
    split = list(halves())
    names = ["ratio", "arrival", "near", "far", "shift"]
    save(
        "ground_halves.csv",
        "midnight hours center " + " ".join(f"{key}_{i}" for i in (1, 2) for key in names),
        split,
    )
    dates = np.array([r[0] for r in split])
    h = np.array([r[1] for r in split])
    y = np.log([r[3:] for r in split])
    z = residuals(y, h[:, None] == np.unique(h))
    nights = dates[:, None] == np.unique(dates)
    avg = (nights.T @ z) / nights.sum(0)[:, None]
    save(
        "ground_repeat.csv",
        "unit " + " ".join(names),
        [
            [label, *np.diag(np.corrcoef(values.T), len(names))]
            for label, values in (("hour", z), ("night", avg))
        ],
    )


if __name__ == "__main__":
    main()
