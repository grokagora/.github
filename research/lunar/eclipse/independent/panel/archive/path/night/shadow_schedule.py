# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Match each Hadley eclipse by subsolar longitude one lunation to either side."""

import sys
from datetime import datetime, timedelta
from math import atan2, cos, sin
from pathlib import Path

from clock_io import HERE, rows, save
from scipy.optimize import brentq

GEOMETRY = HERE.parents[4] / "geometry"
sys.path.insert(0, str(GEOMETRY))
import eclipse

OUT = Path(__file__).resolve().parent


def longitude(utc):
    sun = eclipse.spice.spkpos("SUN", eclipse.et(utc), "MOON_ME_DE440_ME421", "LT+S", "MOON")[0]
    return atan2(sun[1], sun[0])


def match(center, side):
    if not side:
        return timedelta()
    target = longitude(center)

    def phase(days):
        d = longitude(center + timedelta(days=days)) - target
        return atan2(sin(d), cos(d))

    days = brentq(phase, 29.53 * side - 2, 29.53 * side + 2)
    return timedelta(seconds=round(86400 * days))


def stamp(r, k):
    return datetime.fromisoformat(r[k + "_utc"].removesuffix("Z"))


def schedule():
    events = [r for r in rows(GEOMETRY / "contacts.csv") if r["station"] == "S15" and r["first_utc"]]
    hour = timedelta(hours=1)
    for r in events:
        if not int(r["deployed"]) or float(r["peak_fraction"]) < 0.5:
            continue
        centers = [
            stamp(r, "first") - hour,
            stamp(r, "half_in"),
            stamp(r, "peak"),
            stamp(r, "half_out"),
            stamp(r, "last") + hour,
        ]
        for side in (-1, 0, 1):
            delta = match(centers[2], side)
            start, end = centers[0] + delta - hour / 2, centers[-1] + delta + hour / 2
            if start < datetime(1971, 7, 31) or end >= datetime(1977, 10, 1):
                continue
            if side and any(stamp(a, "first") < end and stamp(a, "last") > start for a in events):
                continue
            yield [
                r["date"],
                int(bool(r["full_in_utc"])),
                r["peak_fraction"],
                side,
                *[(t + delta).isoformat() for t in centers],
            ]


if __name__ == "__main__":
    eclipse.kernels()
    save(
        OUT / "shadow_schedule.csv", "date full depth side before ingress peak egress after", schedule()
    )
