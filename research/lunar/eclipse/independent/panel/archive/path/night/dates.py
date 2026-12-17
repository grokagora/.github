"""Find the hour nearest minimum solar altitude at the Hadley seismometer."""

import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "geometry"))
from eclipse import SITES, kernels, spice


def midnight_hours():
    kernels()
    start = datetime(1971, 8, 1)
    count = (datetime(1977, 10, 1) - start).days * 24
    lat, lon = np.deg2rad(SITES["S15"][:2])
    zenith = [np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]
    hours = [(start + timedelta(hours=i)).isoformat() for i in range(-1, count + 1)]
    v, _ = spice.spkpos("SUN", spice.str2et(hours), "MOON_ME_DE440_ME421", "LT+S", "MOON")
    alt = (v @ zenith) / np.linalg.norm(v, axis=1)
    return [t for t, a, b, c in zip(hours[1:], alt, alt[1:], alt[2:]) if a > b < c]


if __name__ == "__main__":
    (HERE / "dates.csv").write_text("utc\n" + "\n".join(midnight_hours()) + "\n")
