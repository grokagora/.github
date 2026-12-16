# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Exploratory rise times for known A74 events, candidate pairs and timing subsets."""

import argparse
from itertools import combinations

import numpy as np

from edges import HERE, HORIZONTAL, RATE, STATIONS, configure, normalized, records, rows, save
from rise import gravity, rise

SITES = ("17", "15", "16", "14", "12")
LENGTHS = (300, 330, 360, 420, 480, 540, 600)


def events():
    for r in rows(HERE / "offsets.csv"):
        if r["family"] == "A74":
            yield r["event"][:8], r["tape"], float(r["aligned_s"]), 0
    for r in rows(HERE / "lsg.csv"):
        if r["family"] == "A74" and r["kind"] == "primary" and r["meets_rank"] == "1":
            yield r["id"], r["tape"], float(r["aligned_s"]), float(r["offset_s"])


def waveforms():
    configure(STATIONS, HORIZONTAL)
    for day, tape, anchor, lag in events():
        samples = {}
        t = round(anchor*RATE)
        for station, record in zip(STATIONS, records(day, STATIONS), strict=True):
            data, gaps = record
            if gaps[t:t+600*RATE].any():
                raise ValueError(f"{day} S{station} contains a gap")
            samples[station] = data[:, t:t+600*RATE]
        rec = gravity.decode(tape, int(day[-3:]))
        i = round((anchor + lag - rec.start)*gravity.RATE)
        if not rec.valid[i]:
            raise ValueError(f"{day} S17 invalid")
        samples["17"] = rec.samples[None, i:i+gravity.WIDTH]
        yield samples


def comparisons(traces):
    x = normalized(np.stack(traces))
    products = {(i, j): (x[i]*x[j]).mean(axis=0).reshape(600, -1).mean(axis=1)*x.shape[-1]
                for i, j in combinations(range(len(x)), 2)}
    yield "known", np.mean([x for (i, j), x in products.items() if j < 3], axis=0)
    yield "candidates", products[3, 4]
    for j, label in ((3, "march"), (4, "may")):
        yield label, np.mean([products[i, j] for i in range(3)], axis=0)
    yield "all", np.mean(list(products.values()), axis=0)
    for omit, (day, *_) in enumerate(events()):
        yield f"omit-{day}", np.mean([x for pair, x in products.items() if omit not in pair], axis=0)


def estimates():
    records = list(waveforms())
    for site in SITES:
        for label, series in comparisons([entry[site] for entry in records]):
            yield (site, label, *(rise(series, n)[0] for n in LENGTHS))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/physical/timing.csv", ("station", "sample", *(f"first_{n}" for n in LENGTHS)),
         estimates(), args.check)
