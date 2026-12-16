"""Look for the predicted high-frequency pattern and all three rival templates."""

import argparse
from datetime import datetime
from functools import lru_cache

import numpy as np
from obspy import UTCDateTime
from scipy import signal
from scipy.ndimage import maximum_filter1d

from acquire_checks import path, segment
from validate_long import ID, load
from scan_gap import FAMILIES, HERE, save
from train import correlate, normalized, rows

SITES = ("14", "15", "16")
RATE = 16
WIDTH = RATE * 480
LAG = RATE // 4
HEADER = (*ID, "station", "lag_s", "correlation", "shifts", "at_least_as_high",
          "rival", "rival_abs", "rank_pass", "passes")


def extract(raw, stamp, site, offset):
    if not raw:
        return None
    clock = raw.select(station="S"+site, channel="ATT")
    sensor = raw.select(station="S"+site, channel="SHZ")
    if len(clock) != 1 or len(sensor) != 1:
        return None
    clock, sensor = clock[0], sensor[0]
    valid = clock.data != -1
    active = sensor.data != -1
    if valid.sum() < 2 or active.sum() < 2:
        return None
    nominal = clock.times(reftime=stamp)[valid]
    true = clock.data[valid] - stamp.timestamp
    ts = sensor.times(reftime=stamp)[active]
    corrected = ts + np.interp(ts, nominal, true - nominal)
    if np.any(np.diff(corrected) <= 0):
        return None
    grid = offset + np.arange(28800 * 53)/53
    x = np.interp(grid, corrected, sensor.data[active].astype(float))
    bad = np.zeros(len(x), bool)
    for times in (true, corrected):
        bad |= (grid <= times[0]+5) | (grid >= times[-1]-5)
        for i in np.flatnonzero(np.diff(times) > 2):
            lo = np.searchsorted(grid, times[i]-5)
            hi = np.searchsorted(grid, times[i+1]+5, side="right")
            bad[lo:hi] = True
    if bad.all():
        return None
    filt = signal.butter(4, [1.4,2.4], btype="bandpass", fs=53, output="sos")
    band = signal.sosfiltfilt(filt, x)
    cap = 6 * 1.4826 * np.median(abs(band[~bad]))
    if cap < 1e-10:
        return None
    axis = offset + np.arange(28800 * RATE)/RATE
    samples = np.interp(axis, grid, np.clip(band, -cap, cap))
    count = np.cumsum(np.r_[0, np.interp(axis, grid, bad) != 0])
    clear = count[WIDTH:] == count[:-WIDTH]
    return samples, ~maximum_filter1d(~clear, size=2*LAG+1, mode="constant", cval=True)


@lru_cache(maxsize=1)
def read_window(stage, day, offset, stream):
    stamp = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    data = load(path(stage, day, offset), stream)
    return {s:extract(data,stamp,s,offset) for s in SITES}


def signals(row, stage, stream=False):
    anchor = float(row["anchor_s"])
    start = segment(row["day"], anchor)
    wave = read_window(stage, row["day"], start, stream)
    idx = round((anchor+120-start)*RATE)
    for site, data in wave.items():
        if data is not None and not data[1][idx]:
            data = None
        yield site, idx, data


def training():
    for row in rows(HERE.parent/"offsets.csv"):
        yield dict(pool="training", day=row["event"][:8], anchor_s=row["aligned_s"],
                   family=row["family"], sign=row["sign"])


def library():
    clips = {}
    for row in training():
        for site, idx, data in signals(row, "reference"):
            if data is not None:
                key = site, row["family"], row["day"]
                if key in clips:
                    raise ValueError(f"Duplicate reference {key}")
                clips[key] = int(row["sign"])*normalized(data[0][idx:idx+WIDTH])
    return clips


def evaluate(row, clips, stage, stream):
    target = row["family"]
    for site, idx, data in signals(row, stage, stream):
        keys = (*(row[k] for k in ID), site)
        missing = (*keys, "", "", "", "", "", "", 0, 0)
        if data is None:
            yield missing
            continue
        templates = {}
        for family in FAMILIES:
            refs = [x for (s,f,d), x in clips.items() if s==site and f==family and
                    (stage!="reference" or f!=target or d!=row["day"])]
            if len(refs) >= 2:
                templates[family] = normalized(np.sum(refs,axis=0))
        if target not in templates:
            yield missing
            continue
        x, valid = data
        scores = int(row["sign"])*correlate(templates[target], x)
        local = slice(idx-LAG, idx+LAG+1)
        lag = int(np.argmax(scores[local]))-LAG
        peak = scores[idx+lag]
        shifts = np.arange(idx%RATE,len(scores),RATE)
        shifts = shifts[(abs(shifts-idx)>1200*RATE) & valid[shifts]]
        high = int(np.count_nonzero(maximum_filter1d(scores,2*LAG+1)[shifts] >= peak))
        ok = len(shifts)>=10000 and peak>0 and (high+1)*3840 <= len(shifts)+1
        segment_x = x[idx-LAG:idx+WIDTH+LAG]
        rivals = [(max(abs(correlate(t,segment_x))),name)
                  for name,t in templates.items() if name!=target]
        rival, name = max(rivals, default=(0.,""))
        passed = ok and len(rivals)==3 and peak>rival
        yield (*keys, lag/RATE, f"{peak:.8f}", len(shifts), high, name,
               f"{rival:.8f}", int(ok), int(passed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("short","reference"))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stream", action="store_true")
    args = parser.parse_args()
    clips = library()
    forecasts = training() if args.stage=="reference" else rows(HERE/"challenge.csv")
    outcomes = []
    for row in forecasts:
        for record in evaluate(row, clips, args.stage, args.stream):
            outcomes.append(record)
            print(*record,flush=True)
    save(args.stage, HEADER, outcomes, args.check)
