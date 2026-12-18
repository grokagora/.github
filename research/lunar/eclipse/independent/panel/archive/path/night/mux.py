"""Test whether the annual signal is confined to particular ADC word positions."""

import argparse
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from receivers import VALID, by_receiver, frames, pooled, read, save

ADJACENT = np.diff(VALID) == 2
PAIRS = VALID[:-1][ADJACENT]
FIELDS = ["all", "without_parity", "early", "touch38", "odd", "even"]


def scans(data):
    groups = list(by_receiver(data))
    kept = pooled(groups)
    kept = kept[kept[:, 2] <= 8]
    matches = []
    for receiver, group in groups:
        keys = group[np.isin(group[:, 0], kept[:, 0]), 0]
        rows = np.unique(data[data[:, 1] == int(receiver)], axis=0)
        first = np.searchsorted(rows[:, 0], keys)
        matches.append(rows[first[:, None] + np.arange(90)])
    b = np.vstack(matches)
    b = b[np.argsort(b[:, 0, 0])]
    if not np.array_equal(b[:, 38, 0], kept[:, 5]):
        raise ValueError("Check frame alignment")
    w = b[:, :, 4]
    sp = b[:, :, 5:]
    d = np.diff(sp, axis=2)[:, :, ADJACENT]
    if not np.allclose(np.sqrt((d * d).mean(axis=(1, 2))), kept[:, 1], atol=1e-10, rtol=0):
        raise ValueError("Check short-period samples")
    return w, sp, d


def rms(d):
    return np.median(np.sqrt(np.mean(d * d, axis=tuple(range(1, d.ndim)))))


def thermal(w):
    # DL-07 is a science word on the seismic converter, not the station housekeeping ADC.
    delta = np.diff(w[:, ::2], axis=1)
    delta = delta[np.max(abs(delta), axis=1) <= 8]
    return [len(delta), np.sqrt(np.mean(delta * delta))]


def contrast(sp):
    return (sp[:, ::2] - sp[:, 1::2]).mean(axis=(0, 1))


def metrics(data):
    w, sp, d = scans(data)
    alternating = d.reshape(len(d), 45, 2, -1)
    residual = alternating - alternating.mean(axis=1, keepdims=True)
    values = [
        rms(d),
        rms(residual),
        rms(d[:, :, np.isin(PAIRS, [18, 20])]),
        rms(d[:, :, np.isin(PAIRS, [36, 38])]),
        rms(d[:, ::2]),
        rms(d[:, 1::2]),
    ]
    values.extend(np.median(np.sqrt((d * d).mean(axis=1)), axis=0))
    return [len(w), *thermal(w), *values, *contrast(sp)]


def score(x, values):
    for j, name in enumerate(FIELDS + [f"{i}_{i + 2}" for i in PAIRS]):
        y = np.log(values[:, 3 + j])
        slope = np.polyfit(x, y, 1)[0]
        yield [name, len(y), round(np.corrcoef(x, y)[0, 1], 6), round(100 * np.expm1(2 * slope), 4)]
    y = values[:, 2]
    yield ["dl07", len(y), round(np.corrcoef(x, y)[0, 1], 6), ""]
    print(f"DL-07 zero RMS nights: {int((y == 0).sum())}")
    print(f"DL-07 vs log SHZ: {np.corrcoef(y, np.log(values[:, 3]))[0, 1]:+.6f}")


def incident(root, cache):
    for row in read(root / "heater_tapes.csv"):
        day = row["begin"][:10]
        row["utc"] = day + "T00:00:00"
        data = frames(cache, row, 86400000)
        w, sp, _ = scans(data[data[:, 0] >= 0])
        yield [day, len(sp), np.median(w[:, ::2]), np.median(w[:, 1::2]), *np.round(contrast(sp), 8)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--event-cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    daily = root.parents[3] / ".raw"
    sources = defaultdict(list)
    for row in read(root / "thermal.csv") + read(root / "gain_tapes.csv"):
        cache = args.cache or (daily if row["file"].startswith("p15s/") else root / ".raw")
        sources[row["utc"]].append((cache, row))
    dates = [r["utc"] for r in read(root / "midnights.csv")]
    values = np.array([metrics(np.vstack([frames(*r) for r in sources[t]])) for t in dates])
    days = [(datetime.fromisoformat(t) - datetime(1972, 2, 1)).total_seconds() / 86400 for t in dates]
    x = np.cos(2 * np.pi * np.array(days) / 365.2422)
    offsets = [f"odd_minus_even_{i}" for i in VALID]
    fields = ["utc", "scans", "dl07_scans", "dl07_rms", *FIELDS, *[f"pair_{i}" for i in PAIRS]]
    rows = [[t, int(v[0]), int(v[1]), *np.round(v[2:], 9)] for t, v in zip(dates, values)]
    save("mux.csv", fields + offsets, rows, args.check)
    save("mux_scores.csv", ["subset", "n", "r", "contrast_pct"], score(x, values), args.check)
    save(
        "mux_days.csv",
        ["day", "scans", "dl07", "tidal_y", *offsets],
        incident(root, args.event_cache or args.cache or daily),
        args.check,
    )


if __name__ == "__main__":
    main()
