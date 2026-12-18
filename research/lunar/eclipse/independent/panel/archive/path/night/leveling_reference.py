"""Compare the September pulse order with scheduled July leveling and its surroundings."""

import argparse
from datetime import datetime
from pathlib import Path

import numpy as np
from clock_io import HERE, save
from leveling_pattern import slopes
from leveling_replay import data, lag, rms
from scipy.signal import find_peaks

SPANS = (
    ("1.1", "1971-07-31T22:25", 1),
    ("1.1", "1971-07-31T22:28", 5),
    ("1.1", "1971-07-31T22:35", 11),
    ("1.1", "1971-07-31T22:46:30", 1),
    ("1.53", "1971-09-21T19:22", 2),
    ("1.53", "1971-09-22T01:10", 3),
    ("1.53", "1971-09-22T10:30", 60),
    ("1.53", "1971-09-22T17:09:10", 2),
)


def compare(cache):
    for tape, stamp, minutes in SPANS:
        # The XA hour contains two short clock excursions with uninterrupted frame numbers.
        t, n, (_, position, _, _), s = data(
            cache, tape, datetime.fromisoformat(stamp), minutes, jitter_ms=30 if minutes == 60 else 15
        )
        x = position[n % 2 == 0]
        z = position[n % 2 == 1]
        peak, period = max((lag(s, k), k) for k in range(133, 266))
        d = slopes(s.ravel())
        for distance in (24, 30, 36, 40):
            k = find_peaks(abs(d), height=10, distance=distance)[0]
            v = np.sign(d[k])
            yield [
                stamp,
                minutes,
                len(t),
                x.min(),
                np.median(x),
                x.max(),
                z.min(),
                np.median(z),
                z.max(),
                rms(s),
                peak,
                period,
                distance,
                len(k),
                np.sum(v[4:] == v[:-4]),
                len(k) - 4,
                np.median(k[4:] - k[:-4]),
                "".join("+" if a > 0 else "-" for a in v[:12]),
            ]


def commands(cache):
    t, _, (_, _, _, cv), _ = data(cache, "1.1", datetime(1971, 7, 31, 22, 25), 26)
    for i in np.flatnonzero((cv < 255) & (cv % 2 == 1)):
        yield t[i], f"{cv[i] // 2:03o}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("leveling_july.csv", "frame_utc octal", commands(args.cache))
    save(
        "leveling_reference.csv",
        "start minutes frames x_min x_med x_max z_min z_med z_max rms r_peak lag spacing pulses matches pairs span signs",
        compare(args.cache),
    )
