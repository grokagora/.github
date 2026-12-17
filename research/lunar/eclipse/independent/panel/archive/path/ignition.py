"""Reproduce the 2 August 1971 Apollo 15 LSM comparison using field.py and NumPy."""

import argparse
from datetime import datetime
from pathlib import Path

import numpy as np

import field

IGNITION = 17 * 3600 + 11 * 60 + 23.2
BURN = 430.9
STEP = field.STEP_US / 1e6


def pairs(times, magnitude):
    offsets = np.arange(-720, 721)
    centers = IGNITION + 120 * offsets
    centers = centers[(centers >= 60) & (centers <= 86400 - 60)]
    rows = []
    for center in centers:
        i, j, k = np.searchsorted(times, center + np.array([-60, 0, 60]))
        if min(j - i, k - j) < 0.90 * 60 / STEP:
            continue
        change = np.median(magnitude[j:k]) - np.median(magnitude[i:j])
        rows.append((change, field.utc(center)))
    print("Eligible pairs including ignition", len(rows))
    print("Largest changes", sorted(rows, reverse=True)[:3])


def spans(times, xyz):
    mag = np.linalg.norm(xyz, axis=1)
    for k in (-1, 0, 1):
        a = IGNITION + k * BURN
        i, j = np.searchsorted(times, [a, a + BURN])
        print(
            field.utc(a), "valid", j - i, "median nT", np.median(mag[i:j]), "X SD nT", np.std(xyz[i:j, 0])
        )


def scan(times, x):
    # These windows overlap each other. Their ranks are descriptive only.
    windows = []
    for start in IGNITION + np.arange(-8640, 8641) * 10:
        if start < 0 or start + BURN > 86400:
            continue
        i, j = np.searchsorted(times, [start, start + BURN])
        if j - i < 0.80 * BURN / STEP:
            continue
        windows.append((np.std(x[i:j]), start))
    outside = [(sd, a) for sd, a in windows if abs(a - IGNITION) >= BURN]
    for group in (windows, outside):
        peak, at = max(group)
        print("Windows", len(group), "peak X SD nT", peak, "start", field.utc(at))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    args = parser.parse_args()
    field.DAY = datetime(1971, 8, 2)
    field.EPOCH_MS = 214 * 86400000
    raw = list(field.vectors(args.cache))
    t = np.array([s for s, _ in raw])
    valid = np.array([v is not None for _, v in raw])
    xyz = np.array([v for _, v in raw if v is not None])
    mag = np.linalg.norm(xyz, axis=1)
    pairs(t[valid], mag)
    spans(t[valid], xyz)
    scan(t[valid], xyz[:, 0])
    for seconds in (60, BURN):
        for k in (-1, 0, 1):
            a = IGNITION + k * seconds
            window = (t >= a) & (t < a + seconds)
            m = mag[window[valid]]
            missing = np.count_nonzero(window & ~valid)
            lower = np.median(np.r_[m, np.zeros(missing)])
            upper = np.median(np.r_[m, np.full(missing, np.inf)])
            print(
                field.utc(a),
                seconds,
                "s, valid",
                len(m),
                "missing",
                missing,
                "median bounds",
                lower,
                np.median(m),
                upper,
            )
    print("Filtered product, same instrument")
    filtered = np.array([(s, *v) for s, v in field.decimated(args.cache) if max(map(abs, v)) < 200])
    spans(filtered[:, 0], filtered[:, 1:])


if __name__ == "__main__":
    main()
