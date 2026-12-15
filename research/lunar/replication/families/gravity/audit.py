# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Contrast the two times and check raw frame counts for exact repeats."""

import argparse

import numpy as np
from scipy.ndimage import maximum_filter1d

from align import RATE, records, save, signal_a7, trace
from gravity import TARGET, frames, measurements


def repeats():
    for pkg, station in enumerate(("12", "15", "16", "14", "17"), 1):
        times, data = frames(TARGET[0], 147, pkg)
        previous, raw = frames("16.19", 146, pkg)
        words = range(4, 65, 2) if pkg == 5 else [i + j for i in range(0, 64, 16) for j in (9, 11, 13)]
        a, b = np.searchsorted(times, (65567, 66707))
        curr = measurements(data, words).astype(">u2")
        prev = measurements(raw, words).astype(">u2")
        choices = [x.tobytes() for x in (prev, curr[:a], curr[b:])]
        blocks = [curr[i:i+32].tobytes() for i in range(a, b-31, 32)]
        hits = sum(any(block in archive for archive in choices) for block in blocks)
        yield (station, f"{previous[0]:.3f}", f"{previous[-1]:.3f}", f"{times[a]:.3f}",
               f"{times[b-1]:.3f}", f"{np.max(np.diff(times[a:b])):.3f}", len(blocks), hits)


def contrast():
    signal_a7.trace = trace
    stations = ("12", "14", "15", "16")
    signal_a7.CHANNELS = {s: ("mh1", "mh2", "mhz") if s != "14" else ("mh1", "mh2")
                          for s in stations}
    for station, (data, bad) in zip(stations, records("1977-147", stations), strict=True):
        width = 480*RATE
        valid = ~maximum_filter1d(bad, width)
        baseline = np.median((data[:, ~bad])**2, axis=1)
        for pos, x in enumerate(data):
            if baseline[pos] <= 0:
                continue
            power = np.cumsum(np.r_[0, x**2])
            rms = np.sqrt(np.maximum(0, (power[width:] - power[:-width])/width))
            pool = rms[valid[width//2:1-width//2]][::RATE]
            for t in (65567, 67380):
                for start in (-480, 120, 660):
                    i = (t + start)*RATE
                    if bad[i:i+width].any():
                        continue
                    ratio = rms[i]/np.median(pool)
                    fraction = (1 + (pool >= rms[i]).sum())/(1+len(pool))
                    yield station, signal_a7.CHANNELS[station][pos], t, start, f"{ratio:.4f}", f"{fraction:.6f}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("families/gravity/repeats.csv", ("station", "previous_first_s", "previous_last_s", "first_s",
         "last_s", "max_step_s", "blocks", "copies"), repeats(), args.check)
    save("families/gravity/contrast.csv", ("station", "component", "anchor_s", "offset_s", "rms_ratio",
         "rms_tail"), contrast(), args.check)
