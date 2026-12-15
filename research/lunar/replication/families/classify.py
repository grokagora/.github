# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Classify two-station horizontal waveforms, keeping early lags fixed in the coda."""

import argparse
import sys
from datetime import datetime
from functools import lru_cache
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read

from design import DAYS, HELD, PRIOR, REFERENCES

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import signal_a7
from flanks.run import station_curve
from run import N, events, nearby, save
from signal_a7 import RATE, aligned, correlate, normalized, seconds

STATIONS = ("15", "16")
WIDTH = 480 * RATE
LAG = 120 * RATE
FAMILY = {key: label for label, keys in REFERENCES.items() for key in keys}
VALIDATION = {key: label for label, keys in HELD.items() for key in keys}
QUERY = ("kind", "day", "anchor_s", "event", "actual")
MATCH = ("label", "reference", "lag_s", "sign", "early_15", "early_16", "late_15", "late_16", "score")
pds_trace = signal_a7.trace


@lru_cache(maxsize=2)
def daily(group, day):
    cache = HERE / ".raw" if day in DAYS else HERE.parent / "transfer/neighbors/.raw/iris"
    start = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    path = cache / f"{group}-{day}.mseed"
    if path.stat().st_size == 0:
        return ()
    return read(str(path), format="MSEED", starttime=start + 10, endtime=start + 86390)


def trace(day, station, channel):
    if day not in DAYS and day not in {"1975-304", "1975-305", "1976-048"}:
        return pds_trace(day, station, channel)
    stream = daily("screen" if station in STATIONS else "followup", day)
    selected = [tr for tr in stream if tr.stats.station == "S" + station
                and tr.stats.channel == channel.upper()]
    return selected[0] if len(selected) == 1 else None


def records(day, stations=STATIONS):
    return [aligned(day, station) for station in stations]


def window(pair, anchor, start, pad=0):
    lo = anchor + start * RATE - pad
    hi = lo + WIDTH + 2 * pad
    if lo < 0 or hi > N or any(station is None for station in pair):
        return None
    if any(bad[lo:hi].any() for _, bad in pair):
        return None
    x = np.vstack([data[:, lo:hi] for data, _ in pair])
    # Round-off in the finite response filter can leave tiny residuals on a dead sensor.
    return None if np.any(np.ptp(x, axis=1) < 1e-10) else x


def reference(key):
    pair = records(key[:8])
    t = seconds(key) * RATE
    early = window(pair, t, 120, LAG)
    late = []
    for station in pair:
        if station is None:
            return early, None
        x, bad = station
        ix = slice(t + 660 * RATE - LAG, t + 1140 * RATE + LAG)
        late.append((x[:, ix], bad[ix]))
    return early, late


def compare(query, reference):
    early, late = reference
    a, b = query
    if early is None or late is None or a is None or b is None:
        return None
    curves = np.array([correlate(x, y) for x, y in zip(normalized(a), early, strict=True)])
    mean = curves.mean(axis=0)
    peak = int(np.argmax(abs(mean)))
    sign = 1 if mean[peak] >= 0 else -1
    ix = slice(peak, peak + WIDTH)
    if any(bad[ix].any() for _, bad in late):
        return None
    test = np.vstack([x[:, ix] for x, _ in late])
    if test.shape != b.shape or np.any(np.ptp(test, axis=1) < 1e-10):
        return None
    first = sign * curves[:, peak].reshape(2, 2).mean(axis=1)
    last = sign * np.sum(normalized(b) * normalized(test), axis=1).reshape(2, 2).mean(axis=1)
    score = min(first.mean(), last.mean())
    return ((peak - LAG) / RATE, sign, *first, *last, score)


def choose(matches):
    by_family = {}
    for family, keys in REFERENCES.items():
        valid = [(matches[k][-1], k) for k in keys if matches[k] is not None]
        if len(valid) < 2:
            return "", "incomplete", "", ""
        by_family[family] = sorted(valid, reverse=True)
    label = max(by_family, key=lambda group: by_family[group][1][0])
    score = by_family[label][1][0]
    rival = max(v[0][0] for k, v in by_family.items() if k != label)
    positive = all(min(matches[k][2:6]) > 0 for _, k in by_family[label][:2])
    if score < .06 or score <= rival or not positive:
        return "", "abstain", f"{score:.8f}", f"{rival:.8f}"
    return label, "match", f"{score:.8f}", f"{rival:.8f}"


def search(pair, refs, catalog):
    allowed = np.ones(N, bool)
    for t, _, _ in catalog:
        allowed[max(0, t - 1800 * RATE):t + 1800 * RATE + 1] = False
    valid = np.zeros(N, bool)
    peaks = []
    for name, (early, _) in refs.items():
        if early is None:
            continue
        x, y = [station_curve(st, normalized(block[:, LAG:-LAG]), 120)
                for st, block in zip(pair, np.split(early, 2), strict=True)]
        valid |= np.isfinite(x) & np.isfinite(y)
        score = abs(x + y) / np.sqrt(2)
        hit = allowed & (x * y > 0) & (abs(x) >= 3) & (abs(y) >= 3) & (score >= 8)
        for i in np.flatnonzero(hit):
            peaks.append((score[i], int(i), name, x[i], y[i]))
    chosen = []
    for score, index, name, x, y in sorted(peaks, key=lambda v: (-v[0], v[1], v[2])):
        if any(abs(index - r[0]) < 1800 * RATE for r in chosen):
            continue
        chosen.append((index, name, 1 if x >= 0 else -1, f"{x:.5f}", f"{y:.5f}", f"{score:.5f}"))
        if len(chosen) == 3:
            break
    return chosen, valid.sum() / RATE, (valid & allowed).sum() / RATE


def queries(day, pair, refs, catalog, coverage, selected):
    if day in PRIOR:
        yield ("prior", day, f"{PRIOR[day]:.3f}", "", "")
        return
    local = list(nearby(day, catalog))
    protected = [t for t, _, label in local if label in REFERENCES]
    for t, key, label in local:
        if key[:8] != day:
            continue
        kind = "other"
        if key in VALIDATION:
            kind = "positive"
        elif ((label == "C" or (label.startswith("A") and label[1:].isdigit()
                                and int(label[1:]) > 0 and label not in REFERENCES))
              and all(abs(t - start) > 1800 * RATE for start in protected)):
            kind = "negative"
        yield (kind, day, f"{t / RATE:.3f}", key, label)
    picks, valid, eligible = search(pair, refs, local)
    coverage.append((day, f"{valid:.3f}", f"{eligible:.3f}", len(picks)))
    for i, *rest in picks:
        selected.append((day, f"{i / RATE:.3f}", *rest))
        yield ("unlisted", day, f"{i / RATE:.3f}", "", "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    signal_a7.trace = trace
    signal_a7.CHANNELS = {s: ("mh1", "mh2") for s in ("12", "14", *STATIONS)}
    catalog = list(events())
    refs = {key: reference(key) for key in FAMILY}
    details, decisions, coverage, selected = [], [], [], []
    for day in [*DAYS, *PRIOR]:
        pair = records(day)
        for query in queries(day, pair, refs, catalog, coverage, selected):
            index = round(float(query[2]) * RATE)
            segments = window(pair, index, 120), window(pair, index, 660)
            matches = {key: compare(segments, ref) for key, ref in refs.items()}
            for key, result in matches.items():
                values = [""] * 7
                if result is not None:
                    lag, sign, *scores = result
                    values = [f"{lag:.3f}", sign, *(f"{v:.8f}" for v in scores)]
                details.append((*query, FAMILY[key], key, *values))
            decisions.append((*query, *choose(matches)))
        print(day, flush=True)
    save("families/comparisons.csv", (*QUERY, *MATCH), details, args.check)
    save("families/classifications.csv", (*QUERY, "prediction", "status", "score", "rival"),
         decisions, args.check)
    save("families/coverage.csv", ("day", "valid_s", "eligible_s", "selected"), coverage, args.check)
    save("families/picks.csv", ("day", "anchor_s", "reference", "sign", "s15_z", "s16_z", "screen"),
         selected, args.check)


if __name__ == "__main__":
    main()
