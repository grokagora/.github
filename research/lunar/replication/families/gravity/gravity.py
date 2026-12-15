# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Decode the Apollo 17 gravimeter, calibrate on A22 and test the fixed times."""

import argparse
import csv
from dataclasses import dataclass

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, median_filter

from align import save, signal_a7
from sources import HERE, TAPES, TARGET, path

RATE = 16
WIDTH = 600 * RATE
HEADER = ("kind", "id", "tape", "aligned_s", "sign", "templates", "synthetic_times", "rms_ratio",
          "rms_tail", "offset_s", "correlation", "shifts", "at_least_as_high", "tail", "meets_rank")


@dataclass
class Recording:
    samples: np.ndarray
    valid: np.ndarray
    energy: np.ndarray
    start: int
    times: np.ndarray
    synthetic: np.ndarray


def frames(tape, day, package=5):
    raw = np.fromfile(path(tape), dtype=">u4", offset=32).reshape(-1, 24)
    raw = raw[((raw[:, 1] >> 21) & 7) == package]
    ms = ((raw[:, 0].astype(np.int64) & 0x7fffffff) << 4) + (raw[:, 1] >> 28)
    times = (ms - day * 86400000) / 1000
    nominal = (raw[:, 1] >> 16) & 31
    # Keep locked frames with signal present. Repeated tape sections have backward times.
    good = ((nominal == 3) & (times > -43200) & (times < 129600)
            & (abs(times - median_filter(times, 5, mode="nearest")) < 2))
    t = times[good]
    keep = np.r_[True, t[1:] > np.maximum.accumulate(t[:-1]) + .55]
    return t[keep], raw[good][keep]


def measurements(raw, words):
    # Three 10-bit measurements per 32-bit word, separated by two unused bits.
    number = np.array(words, dtype=np.uint32) - 1
    return ((raw[:, 2 + number//3] >> (22 - 11 * (number % 3))) & 1023).astype(float)


def running_sum(x):
    cumul = np.cumsum(np.r_[0, x])
    return cumul[WIDTH:] - cumul[:-WIDTH]


def decode(tape, day):
    t, frames17 = frames(tape, day)
    samples = 511 - measurements(frames17, range(4, 65, 2))
    times = (t[:, None] + np.arange(1, 32)/53).ravel()
    start, stop = int(np.ceil(times[0])), int(times[-1])
    grid = np.arange((stop-start)*53) / 53 + start
    x = np.interp(grid, times, samples.ravel())
    sos = signal.butter(4, [1.4, 1.8], btype="bandpass", fs=53, output="sos")
    band = signal.sosfiltfilt(sos, x)
    axis = np.arange((stop-start)*RATE)/RATE + start
    filtered = np.interp(axis, grid, band)
    bad = (axis <= times[0] + 5) | (axis >= times[-1] - 5)
    for i in np.flatnonzero(np.diff(times) > 2):
        bad[np.searchsorted(axis, times[i]-5):np.searchsorted(axis, times[i+1]+5, side="right")] = True
    limit = 6 * 1.4826 * np.median(abs(filtered[~bad]))
    data = np.clip(filtered, -limit, limit)
    energy = np.sqrt(np.maximum(0, running_sum(data**2)/WIDTH))
    valid = (running_sum(bad) == 0) & (energy > 1e-10)
    return Recording(data, valid, energy, start, t, frames17[:, 0] >> 31)


def templates(rows, records):
    result = {}
    for key, rec in records.items():
        row = rows[key]
        i = round((float(row["aligned_s"]) - rec.start)*RATE)
        if 0 <= i < len(rec.valid) and rec.valid[i]:
            result[key] = int(row["sign"]) * signal_a7.normalized(rec.samples[i:i+WIDTH])
    return result


def percentile(x, null):
    above = int((null >= x).sum())
    return above, (1 + above) / (1 + len(null))


def test(kind, key, tape, anchor, sign, rec, training):
    refs = [x for event, x in training.items() if event != key]
    synth = rec.synthetic[(rec.times >= anchor) & (rec.times < anchor+600)].sum()
    base = (kind, key, tape, f"{anchor:.3f}", sign, len(refs), synth)
    i = round((anchor - rec.start)*RATE)
    width = 120*RATE if kind == "catalog" else RATE//4
    if i < width or i+width >= len(rec.valid) or not rec.valid[i] or len(refs) < 2:
        return (*base, *[""]*7, 0)
    template = signal_a7.normalized(np.sum(refs, axis=0))
    corr = signal_a7.correlate(template, rec.samples)
    stat = abs(corr) if kind == "catalog" else sign * corr
    scored = maximum_filter1d(stat, size=2*width+1)
    # Each control has to allow the entire search used at the test time.
    valid = ~maximum_filter1d(~rec.valid, size=2*width+1, mode="constant", cval=True)
    if not valid[i]:
        return (*base, *[""]*7, 0)
    shifts = np.arange(i % RATE, len(scored), RATE)
    shifts = shifts[(abs(shifts-i) > 1200*RATE) & valid[shifts]]
    high, p = percentile(scored[i], scored[shifts])
    peak = i - width + int(np.argmax(stat[i-width:i+width+1]))
    energy = rec.energy[shifts]
    _, tail = percentile(rec.energy[i], energy)
    passed = len(shifts) >= 10000 and p <= (.01 if kind == "known" else .005)
    return (*base, f"{rec.energy[i]/np.median(energy):.6f}", f"{tail:.8f}",
            f"{(peak-i)/RATE:.4f}", f"{corr[peak]:.8f}", len(shifts), high, f"{p:.8f}", int(passed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--calibrate-only", action="store_true")
    args = parser.parse_args()
    with (HERE / "predictions.csv").open() as source:
        rows = {r["event"]: r for r in csv.DictReader(source) if int(r["eligible"])}
    records = {key: decode(TAPES[key][0], int(key[5:8])) for key in rows}
    refs = templates(rows, records)
    results = [test("known", k, TAPES[k][0], float(r["aligned_s"]), int(r["sign"]), records[k], refs)
               for k, r in rows.items()]
    save("families/gravity/calibration.csv", HEADER, results, args.check)
    if args.calibrate_only:
        return
    target = decode(TARGET[0], 147)
    tests = [test(kind, "1977-147", TARGET[0], time, 1, target, refs)
             for kind, time in (("candidate", 65567), ("catalog", 67380))]
    save("families/gravity/tests.csv", HEADER, tests, args.check)


if __name__ == "__main__":
    main()
