# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Scan the reserved work tapes at S15 and S16 before inspecting S14."""

import argparse
from datetime import datetime, timedelta

import numpy as np
from scipy.ndimage import maximum_filter1d

from sp import (RATE, ROOT, WIDTH, Event, bandpass, correlate, decode, events, grid, gravity,
                match, normalized, raw, rows, save, tape_path)
from acquire_data import sources

gravity.path = lambda tape: sources.path(tape) if tape == sources.TARGET[0] else tape_path(tape)
TRAIN_HEADER = ("family", "date", "station", "lag_s", "correlation", "shifts", "at_least_as_high", "tail")
COVER_HEADER = ("date", "tape", "shifts", "exposure_s", "seen15", "seen16")
PEAK_HEADER = ("date", "tape", "anchor_s", "family", "sign", "z15", "z16", "score",
               "nearest", "label", "offset_s", "group", "test")


def training():
    for row in rows(ROOT / "offsets.csv"):
        e = Event("training", row["event"][:8], row["tape"], float(row["aligned_s"]), int(row["sign"]))
        yield row["family"], e


def withheld():
    tapes = {r["tape"]: r["day"] for r in rows(ROOT / "tapes.csv")}
    tapes.update({tape: k[:8] for k, (tape, _) in sources.TAPES.items()})
    tapes[sources.TARGET[0]] = "1977-147"
    seen = {e.tape for e in events()} | {e.tape for _, e in training()}
    for tape, day in sorted(tapes.items(), key=lambda p: p[1]):
        if tape not in seen:
            yield Event("reserved", day, tape, 0, 1)


def prepare(station, diagnostics):
    templates = {}
    for family, e in training():
        result = decode(e, station)
        if result is None:
            continue
        data, _, i = result
        templates.setdefault(family, {})[e] = normalized(data[i:i+WIDTH])
    for family, e in training():
        refs = [x for k, x in templates[family].items() if k != e]
        diagnostics.append((family, e.date, station, *match(decode(e, station), refs)))
    return {f: normalized(sum(blocks.values())) for f, blocks in templates.items() if len(blocks) >= 2}


def timeline(e, station):
    samples = raw(e, station)
    if samples is None:
        return None
    t, x, bad = grid(*samples)
    data, valid = bandpass(t, x, bad, (1.4, 2.4))
    return round(t[0]-120)*RATE, data, valid


def score(template, record):
    _, data, valid = record
    corr = correlate(template, data)
    deviations = corr - np.median(corr[valid])
    scale = 1.4826 * np.median(abs(deviations[valid]))
    if scale < 1e-10:
        raise ValueError("No variation in short-period data")
    return deviations / scale


def sweep(event, stacks, coverage):
    pair = [timeline(event, station) for station in (15, 16)]
    available = tuple(int(block is not None and block[2].any()) for block in pair)
    if not all(available):
        coverage.append((event.date, event.tape, 0, 0, *available))
        return
    lo = max(t for t, _, _ in pair)
    hi = min(t+len(valid) for t, _, valid in pair)
    cuts = [slice(lo-t, hi-t) for t, _, _ in pair]
    good = pair[0][2][cuts[0]] & pair[1][2][cuts[1]]
    coverage.append((event.date, event.tape, good.sum(), good.sum()/RATE, *available))
    for f in stacks[0].keys() & stacks[1].keys():
        a, b = [score(stk[f], rec)[ix] for stk, rec, ix in zip(stacks, pair, cuts, strict=True)]
        total = abs(a+b)/np.sqrt(2)
        ok = good & (a*b > 0) & (abs(a) >= 4) & (abs(b) >= 4) & (total >= 8)
        for i in np.flatnonzero(ok & (total == maximum_filter1d(np.where(ok, total, 0), 3))):
            yield total[i], event.date, event.tape, (lo+i)/RATE, f, a[i], b[i]


def stamp(day, anchor):
    return datetime.strptime(day, "%Y-%j") + timedelta(seconds=anchor)


def select(peaks):
    catalog = []
    for row in rows(ROOT.parent.parent / "events.csv"):
        t = datetime.strptime(row["event"], "%Y-%j-%H%M")
        if t.year in (1976, 1977):
            catalog.append((t, row["event"], row["updated"]+row["cluster"]))
    chosen, quota = [], [8, 8]
    for strength, day, tape, anchor, family, a, b in sorted(peaks, reverse=True):
        t = stamp(day, anchor)
        if any(abs((t-u).total_seconds()) < 1800 for u in chosen):
            continue
        chosen.append(t)
        start, key, label = min(catalog, key=lambda row: abs(t-row[0]))
        offset = (t-start).total_seconds()
        group = "outside" if abs(offset) > 1800 else "near" if abs(offset) <= 180 else "ambiguous"
        pool = int(group == "outside")
        follow = int(quota[pool] > 0)
        quota[pool] -= follow
        yield (day, tape, anchor, family, int(np.sign(a)), f"{a:.5f}", f"{b:.5f}", f"{strength:.5f}",
               key, label, offset, group, follow)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    checks, exposure = [], []
    stacks = [prepare(s, checks) for s in (15, 16)]
    save("five/short/training.csv", TRAIN_HEADER, checks, args.check)
    peaks = []
    for item in withheld():
        peaks.extend(sweep(item, stacks, exposure))
        print(item.tape, exposure[-1][3], flush=True)
    save("five/short/coverage.csv", COVER_HEADER, exposure, args.check)
    save("five/short/peaks.csv", PEAK_HEADER, select(peaks), args.check)
