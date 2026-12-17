# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Control for interpolation and calibration by using the same two 50% edges."""

import csv
from collections import defaultdict
from datetime import datetime, timedelta
from functools import lru_cache
from statistics import median

import numpy as np
from scipy.optimize import brentq

from edges import DAYS, HERE, RADIUS, SITES, area, conic, crossings, entrance, kernels, position, solve, spice, traces


@lru_cache(maxsize=16384)
def both(day, lat, lon):
    start = entrance(day, lat, lon)
    origin = datetime.fromisoformat(day)
    site = position(lat, lon)

    def margin(t):
        return area(conic(origin + timedelta(seconds=t), site)) - .5

    end = brentq(margin, start + 1, start + 21600, xtol=.0001)
    return (start + end)/2


def replay():
    kernels()
    groups = defaultdict(dict)
    for (d, s, c), (t, x) in traces([HERE.parent / f"{n}-raw.csv.gz" for n in ("optical", "shield")]):
        if d in DAYS:
            groups[s, d][c] = crossings(t, x)
    with (HERE / "channels.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["date", "site", "channel", "in_s", "out_s", "out_minus_AX6_s"])
        for (s, d), channels in sorted(groups.items()):
            for ch, (first, last) in sorted(channels.items()):
                gap = last - channels["AX6"][1] if "AX6" in channels else None
                out.writerow([d, s, ch, round(first, 3), round(last, 3), round(gap, 3) if gap is not None else ""])
    measured = {k: np.median(list(v.values()), axis=0).mean() for k, v in groups.items()}
    bias = median(measured["14", d] - both(d, *SITES["S14"][:2]) for d in DAYS)
    for s in ("12", "15"):
        values = {d: measured[s, d] for d in DAYS}
        loc = solve(both, values, DAYS, bias)
        error = RADIUS * spice.vsep(position(*loc), position(*SITES["S" + s][:2]))
        print(s, "half-midpoint", "bias", round(bias, 2), "km", round(error, 2))


if __name__ == "__main__":
    replay()
