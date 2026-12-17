# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Pack two six-byte timing records and approximate the common geometry for browsers."""

import argparse
import csv
import json
from datetime import datetime
from itertools import combinations_with_replacement, product
from pathlib import Path

import numpy as np

from locate import COMMON, HERE, RADIUS, SITES, kernels, midpoint, rows
from optical import measurements


def coefficients(day):
    grid = np.array(list(product((-.15, 0., .15), repeat=3)))
    terms = list(combinations_with_replacement(range(3), 2))
    basis = [[1., *p, *(p[i]*p[j] for i, j in terms)] for p in grid]
    times = [midpoint(day, (p + [1, 0, 0]) * RADIUS) for p in grid]
    return np.linalg.lstsq(basis, times, rcond=None)[0].round(8).tolist()


def pack():
    with (HERE.parent / "moons.csv").open() as fp:
        moons = {r["full_moon_ut"][:10]: datetime.fromisoformat(r["full_moon_ut"])
                 for r in csv.DictReader(fp)}
    model = []
    for day in COMMON:
        t = moons[day]
        model.append({"date": day, "base": t.hour*3600 + t.minute*60, "terms": coefficients(day)})
    stamps = {(s, d): t for s, d, t in rows()}
    packet = bytearray()
    for site in ("12", "15"):
        for event in model:
            t = stamps.get((site, event["date"]))
            if t is None:
                packet.append(0)
                continue
            offset, remainder = divmod(t - event["base"], 30)
            if remainder or abs(offset) > 127:
                raise ValueError(f"Unrepresentable offset for {site} {event['date']}")
            packet.append(128 + int(offset))
    traces = {site: {d: x for d, s, _, x in measurements() if site == s and d in COMMON}
              for site in ("12", "15")}
    refs = {s: [lat, round((lon+180) % 360 - 180, 6)]
            for s in traces for lat, lon, *_ in [SITES["S" + s]]}
    yield "times.bin", packet
    for name, value in (("sky", model), ("sites", refs), ("signals", traces)):
        yield f"{name}.json", (json.dumps(value, separators=(",", ":"), allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    kernels()
    for name, data in pack():
        path = args.out / name
        if args.check:
            if data != path.read_bytes():
                raise ValueError(f"Check {name}")
        else:
            path.write_bytes(data)
