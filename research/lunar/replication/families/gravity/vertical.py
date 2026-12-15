# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Apply the frozen A22 lags to vertical components."""

import argparse
import csv

import numpy as np
from obspy import read
from scipy.ndimage import maximum_filter1d, minimum_filter1d

from align import CACHE, HERE, RATE, classify, records, save, signal_a7, trace, window
from classify import N, WIDTH, correlate, normalized

STATIONS = ("12", "15", "16")


def vertical(day, station, channel):
    if (day, station) != ("1976-101", "12"):
        return trace(day, station, channel)
    start = classify.UTCDateTime("1976-04-10")
    stream = read(str(CACHE / "followup-1976-101.mseed"), format="MSEED",
                  starttime=start+10, endtime=start+86390)
    selected = stream.select(station="S12", channel=channel.upper())
    return selected[0] if len(selected) == 1 else None


def stack(archive, tests):
    refs = {s: {} for s in STATIONS}
    for key, (t, sign) in tests.items():
        for station, record in zip(STATIONS, archive[key], strict=True):
            block = window([record], t, 120)
            if block is not None:
                refs[station][key] = sign * normalized(block[0])
    return refs


def curve(record, refs):
    out = np.full(N, np.nan)
    if record is None or len(refs) < 2:
        return out
    data, bad = record
    x = data[0]
    gaps = np.cumsum(np.r_[0, bad], dtype=int)
    indices = np.arange(len(gaps)-WIDTH)
    anchors = indices-120*RATE
    valid = (gaps[WIDTH:] == gaps[:-WIDTH]) & (anchors >= 0)
    span = maximum_filter1d(x, WIDTH) - minimum_filter1d(x, WIDTH)
    valid &= span[indices + WIDTH//2] >= 1e-10
    scores = correlate(normalized(np.sum(refs, axis=0)), x)
    out[anchors[valid]] = scores[valid]
    return out


def evaluate(key, kind, i, sign, records, refs):
    templates = [[x for k, x in refs[s].items() if k != key] for s in STATIONS]
    counts = list(map(len, templates))
    curves = np.stack([curve(data, t) for data, t in zip(records, templates, strict=True)])
    corr = curves.mean(axis=0)
    width = 120*RATE if kind == "catalog" else 0
    stat = abs(corr) if width else sign * corr
    valid = ~maximum_filter1d(~np.isfinite(stat), size=2*width+1, mode="constant", cval=True)
    total = maximum_filter1d(stat, size=2*width+1)
    shifts = np.arange(i%RATE, N, RATE)
    shifts = shifts[(abs(shifts-i) > 1200*RATE) & valid[shifts]]
    base = (key, kind, f"{i/RATE:.3f}", *counts)
    if not valid[i]:
        return (*base, "", "", "", "", len(shifts), "", "", 0)
    peak = i-width + int(np.argmax(stat[i-width:i+width+1]))
    values = curves[:, peak] * (np.sign(corr[peak]) if width else sign)
    high = int((total[shifts] >= total[i]).sum())
    p = (1+high)/(1+len(shifts))
    known = kind == "known"
    passed = (min(counts) >= 3-known and min(values) > 0 and len(shifts) >= 10000
              and p <= (.01 if known else .005))
    return (*base, f"{(peak-i)/RATE:.3f}", *(f"{v:.8f}" for v in values),
            len(shifts), high, f"{p:.8f}", int(passed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    signal_a7.trace = vertical
    signal_a7.CHANNELS = {s: ("mhz",) for s in STATIONS}
    with (HERE / "predictions.csv").open() as source:
        tests = {r["event"]: (round(float(r["aligned_s"])*RATE), int(r["sign"]))
                 for r in csv.DictReader(source) if int(r["eligible"])}
    archive = {key: records(key[:8], STATIONS) for key in tests}
    refs = stack(archive, tests)
    rows = [evaluate(key, "known", *info, archive[key], refs) for key, info in tests.items()]
    target = records("1977-147", STATIONS)
    for kind, t in (("candidate", 65567), ("catalog", 67380)):
        rows.append(evaluate("1977-147", kind, t*RATE, 1, target, refs))
    header = ("id", "kind", "aligned_s", "n12", "n15", "n16", "offset_s", "s12", "s15",
              "s16", "shifts", "at_least_as_high", "tail", "meets_rank")
    save("families/gravity/vertical.csv", header, rows, args.check)


if __name__ == "__main__":
    main()
