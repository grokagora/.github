"""Measure the 1974 shutdown against the same portions of other lunar nights."""

import argparse
from datetime import datetime

import numpy as np
from receivers import read, save

from night import HERE, START, load

INCIDENT = "1974-09-16T02:00:00"


def offsets():
    first = {r["edge"]: r["first_cmd"] for r in read(HERE / "heater_edges.csv")}
    center = datetime.fromisoformat(INCIDENT)
    return [
        (datetime.fromisoformat(first[key]) - center).total_seconds() / 3600
        for key in ("off", "restore")
    ]


def compare():
    records, events = load(HERE.parents[4])
    times, levels = np.array(records[15]).T
    clear = np.min(abs(np.floor(times[:, None]) - events), axis=1) > 1
    hours = 24 * times[clear] + 0.25
    values = levels[clear]
    shutdown, restore = offsets()
    windows = [
        ("full", shutdown, restore - shutdown),
        ("off24", shutdown, 24),
        ("restore24", restore, 24),
    ]
    for row in read(HERE / "midnights.csv"):
        center = datetime.fromisoformat(row["utc"])
        delta = hours - (center - START).total_seconds() / 3600
        for kind, start, width in windows:
            medians = []
            counts = []
            for n in (-1, 0, 1):
                group = values[(delta >= start + n * width) & (delta < start + (n + 1) * width)]
                counts.append(len(group))
                if len(group) >= width:
                    medians.append(float(np.median(group)))
            if len(medians) != 3:
                continue
            a, b, c = medians
            pct = [100 * (10**d - 1) for d in (b - a, c - b, b - (a + c) / 2)]
            yield [
                row["utc"],
                kind,
                *counts,
                *(round(10**m, 8) for m in medians),
                *(round(p, 4) for p in pct),
            ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    rows = list(compare())
    save(
        "recovery.csv",
        [
            "utc",
            "window",
            "n1",
            "n2",
            "n3",
            "first",
            "middle",
            "last",
            "step1_pct",
            "step2_pct",
            "curve_pct",
        ],
        rows,
        parser.parse_args().check,
    )
    for kind in ("full", "off24", "restore24"):
        pool = [r for r in rows if r[1] == kind]
        (target,) = [r for r in pool if r[0] == INCIDENT]
        print(kind, len(pool), target[2:])
        for j in (-3, -2, -1):
            values = [r[j] for r in pool if r[0] != INCIDENT]
            print(
                int((np.array(values) < target[j]).sum()) + 1,
                np.round(np.percentile(values, [10, 50, 90]), 2),
            )
