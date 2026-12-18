"""Remove one entire lunar night at a time from the three-station amplitude fits."""

import argparse
from datetime import datetime, timedelta

import numpy as np
from heat import EPOCH, YEAR
from receivers import HERE, read, save
from transfer import OFFSETS, SITES


def effects(rows, offset):
    days = sorted(day for day, obs in rows.items() if len(obs) == len(OFFSETS) * len(SITES))
    y = np.log([[rows[d][s, offset] for s in SITES] for d in days])
    y = np.column_stack([y, y[:, 1] - y[:, 2], y[:, 1] - (y[:, 0] + y[:, 2]) / 2])
    t = np.array(
        [
            (datetime.fromisoformat(d) + timedelta(days=offset) - EPOCH).total_seconds() / (86400 * YEAR)
            for d in days
        ]
    )
    x = np.cos(2 * np.pi * t)
    for skip in ["", *days]:
        keep = np.array(days) != skip
        slopes = np.polyfit(x[keep], y[keep], 1)[0]
        yield [offset, skip, keep.sum(), *np.round(100 * np.expm1(2 * slopes), 5)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    data = {}
    for r in read(HERE / "transfer.csv"):
        if r["p50"]:
            data.setdefault(r["utc"], {})[r["station"], int(r["offset_d"])] = float(r["p50"])
    save(
        "influence.csv",
        ["offset", "omit", "n", *SITES, "S15/S16", "ratio"],
        (r for offset in OFFSETS for r in effects(data, offset)),
        parser.parse_args().check,
    )
