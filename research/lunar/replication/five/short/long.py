# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check the two dates in the long-period components of the original tapes."""

import argparse

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

from search import training
from sp import LAG, RATE, WIDTH, correlate, gravity, normalized, save
from reserved import selected

SITES = {12: 1, 14: 4, 15: 2, 16: 3}
SEGMENTS = (120, 660)


def lp_samples(e, station):
    t, frames = gravity.frames(e.tape, int(e.date[5:]), SITES[station])
    components = (9, 11) if station == 14 else (9, 11, 13)
    for k in components:
        samples = gravity.measurements(frames, range(k, 65, 16))
        times = (t[:, None] + ((k-1)/2+8*np.arange(4))/53).ravel()
        yield times, samples.ravel()


def decode_lp(e, station):
    channels = list(lp_samples(e, station))
    start = int(np.ceil(channels[-1][0][0]))
    stop = int(channels[0][0][-1])
    grid = start + np.arange((stop-start)*RATE)/RATE
    bad = (grid < start+5) | (grid >= stop-5)
    sos = signal.butter(4, (.45, 1.35), btype="bandpass", fs=RATE, output="sos")
    results = []
    for t, values in channels:
        for i in np.flatnonzero(np.diff(t) > 2):
            bad[np.searchsorted(grid, t[i]-5):np.searchsorted(grid, t[i+1]+5, side="right")] = True
        x = np.interp(grid, t, values)
        results.append(signal.sosfiltfilt(sos, x))
    data = np.array(results)
    limit = 6 * 1.4826 * np.median(abs(data[:, ~bad]), axis=1, keepdims=True)
    data = np.clip(data, -limit, limit)*e.sign
    count = np.cumsum(np.r_[0, bad])
    valid = count[WIDTH:] == count[:-WIDTH]
    usable = ~maximum_filter1d(~valid, size=2*LAG+1, mode="constant", cval=True)
    return data, usable, round((e.anchor-start)*RATE)


def templates(family, station):
    blocks = {k: [] for k in SEGMENTS}
    for label, e in training():
        if label != family:
            continue
        data, valid, i = decode_lp(e, station)
        for start, segments in blocks.items():
            a = i + start*RATE
            part = data[:, a:a+WIDTH]
            if 0 <= a < len(valid) and valid[a] and np.min(np.ptp(part, axis=1)) > 1e-10:
                segments.append(normalized(part))
    return {start: normalized(sum(parts)) for start, parts in blocks.items() if len(parts) >= 2}


def test(e, station, refs):
    data, valid, i = decode_lp(e, station)
    for start in SEGMENTS:
        a = i + start*RATE
        if start not in refs or not (0 <= a < len(valid) and valid[a]):
            yield (start, *[""]*8, 0)
            continue
        corr = np.array([correlate(ref, x) for ref, x in zip(refs[start], data, strict=True)])
        mean = corr.mean(axis=0)
        scored = maximum_filter1d(mean, size=2*LAG+1)
        shifts = np.arange(a % RATE, len(scored), RATE)
        shifts = shifts[(abs(shifts-a) > 1200*RATE) & valid[shifts]]
        high, tail = gravity.percentile(scored[a], scored[shifts])
        peak = a-LAG+np.argmax(mean[a-LAG:a+LAG+1])
        values = [f"{v:.8f}" for v in corr[:, peak]]
        if station == 14:
            values.append("")
        passed = mean[peak] > 0 and len(shifts) >= 10000 and tail <= .05/16
        yield (start, (peak-a)/RATE, *values, f"{mean[peak]:.8f}", len(shifts), high,
               f"{tail:.8f}", int(passed))


def results():
    for family, e in selected():
        for station in SITES:
            refs = templates(family, station)
            for record in test(e, station, refs):
                yield (family, e.tape, station, *record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    header = ("family", "tape", "station", "start_s", "lag_s", "mh1", "mh2", "mhz", "mean",
              "shifts", "at_least_as_high", "tail", "passes")
    save("five/short/long.csv", header, results(), args.check)
