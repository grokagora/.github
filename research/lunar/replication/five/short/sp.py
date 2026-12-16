# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Test the A74 pattern in the short-period telemetry channels."""

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from train import correlate, gravity, normalized, rows, save, tape_path

gravity.path = tape_path
PACKAGES = {14: 4, 15: 2, 16: 3}
OMIT = {14: {2, 56}, 15: {2, 24, 46, 56}, 16: {2, 46, 56}}
RATE = 16
WIDTH = RATE * 480
LAG = RATE // 4
HEAD = ("kind", "date", "station", "lag_s", "correlation", "shifts", "at_least_as_high",
        "tail", "rank_pass", "supported")


@dataclass(frozen=True)
class Event:
    kind: str
    date: str
    tape: str
    anchor: float
    sign: int


def events():
    for row in rows(ROOT / "offsets.csv"):
        if row["family"] == "A74":
            yield Event("training", row["event"][:8], row["tape"], float(row["aligned_s"]), int(row["sign"]))
    for row in rows(ROOT / "forecasts.csv"):
        yield Event("known", row["event"][:8], row["tape"], float(row["aligned_s"]), int(row["sign"]))
    for row in rows(ROOT / "lsg.csv"):
        if row["family"] == "A74" and row["kind"] == "primary" and row["meets_rank"] == "1":
            yield Event("candidate", row["id"], row["tape"], float(row["aligned_s"]), int(row["sign"]))


def raw(event, station):
    if station == 14 and event.tape in {"2.28", "2.37", "3.20"}:
        return None
    t, frames = gravity.frames(event.tape, int(event.date[5:]), PACKAGES[station])
    if not len(t):
        return None
    words = np.array([w for w in range(2, 65, 2) if w not in OMIT[station]])
    values = gravity.measurements(frames, words)
    times = (t[:, None] + ((words/2-1)/53)).ravel()
    return times, values.ravel()


def grid(times, values):
    start, stop = int(np.ceil(times[0])), int(times[-1])
    hz = np.arange((stop-start)*53) / 53 + start
    x = np.interp(hz, times, values)
    bad = (hz <= times[0]+5) | (hz >= times[-1]-5)
    for i in np.flatnonzero(np.diff(times) > 2):
        bad[np.searchsorted(hz, times[i]-5):np.searchsorted(hz, times[i+1]+5, side="right")] = True
    return hz, x, bad


def bandpass(hz, x, bad, band):
    filt = signal.butter(4, band, btype="bandpass", fs=53, output="sos")
    band = signal.sosfiltfilt(filt, x)
    limit = 6 * 1.4826 * np.median(abs(band[~bad]))
    axis = hz[0] + np.arange(len(hz)//53*RATE) / RATE
    result = np.interp(axis, hz, np.clip(band, -limit, limit))
    valid = np.interp(axis, hz, bad) == 0
    count = np.cumsum(np.r_[0, ~valid])
    valid = count[WIDTH:] == count[:-WIDTH]
    return result, ~maximum_filter1d(~valid, size=2*LAG+1, mode="constant", cval=True)


def decode(event, station, band=(1.4, 2.4)):
    record = raw(event, station)
    if record is None:
        return None
    hz, x, bad = grid(*record)
    start = round((event.anchor + 120 - hz[0])*RATE)
    result, valid = bandpass(hz, x, bad, band)
    if 0 <= start < len(valid) and valid[start] and np.ptp(result[start:start+WIDTH]) > 1e-10:
        return result * event.sign, valid, start


def match(record, refs):
    if record is None or len(refs) < 2:
        return ("", "", "", "", "")
    data, valid, start = record
    corr = correlate(normalized(np.sum(refs, axis=0)), data)
    scored = maximum_filter1d(corr, size=2*LAG+1)
    shifts = np.arange(start % RATE, len(scored), RATE)
    shifts = shifts[(abs(shifts-start) > 1200*RATE) & valid[shifts]]
    high, p = gravity.percentile(scored[start], scored[shifts])
    peak = np.argmax(corr[start-LAG:start+LAG+1]) - LAG
    return f"{peak/RATE:.4f}", f"{scored[start]:.8f}", len(shifts), high, f"{p:.8f}"


def scan(station, decoder=decode):
    templates = {}
    controls = []
    for event in events():
        if event.kind == "training":
            data = decoder(event, station)
            controls.append((event, data))
            if data is not None:
                x, _, i = data
                templates[event] = normalized(x[i:i+WIDTH])
    checks, known = 0, 0
    controls.extend((e, None) for e in events() if e.kind != "training")
    for event, data in controls:
        if event.kind != "training":
            data = decoder(event, station)
        score = match(data, [x for e, x in templates.items() if e != event])
        _, r, count, high, _ = score
        limit = .05 / 6 if event.kind == "candidate" else .01
        passed = bool(r) and count >= 10000 and float(r) > 0 and (high+1)/(count+1) <= limit
        if event.kind != "candidate":
            checks += passed
            known += passed and event.kind == "known"
        supported = int(passed and checks >= 2 and known >= 1) if event.kind == "candidate" else ""
        yield (event.kind, event.date, station, *score, int(passed), supported)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("five/short/matches.csv", HEAD, (row for s in PACKAGES for row in scan(s)), args.check)
