# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare short-period spectra at fixed drill and station times."""

import argparse
from itertools import pairwise
from pathlib import Path

import numpy as np
from motion import HERE, TAPE_WORDS, frames, stamp, table
from pause import SP_WORDS

STARTS = {
    "running": ("17:05:50", "17:07:00", "17:14:00"),
    "off": ("17:04:40", "17:07:37", "17:14:42"),
    "core_running": ("17:52:02", "18:02:12", "18:03:14"),
    "core_off": ("17:53:22", "18:00:35", "18:03:31"),
    "peak": ("17:08:29", "17:10:02", "17:29:10"),
}
FREQ = np.arange(20, 231) / 10
BANDS = {"rotation": 280 / 60, "folded": 53 - 2270 / 60}


def seconds(value):
    h, m, s = map(int, value.split(":"))
    return h * 3600 + m * 60 + s


def data(archive):
    t, fields, _, ok = frames(archive, unpack=True)
    words = np.array(SP_WORDS)
    values = fields[ok][:, [TAPE_WORDS.index(i) for i in words]]
    # Missing words remain gaps in the sampling grid.
    times = t[ok, None] + (words - 2) / 106
    return times.ravel(), values.ravel()


def spectrum(t, y, start):
    first, last = np.searchsorted(t, [start, start + 10])
    x = t[first:last] - start
    v = y[first:last]
    if len(x) < 0.9 * 10 * 53 * len(SP_WORDS) / 32:
        raise ValueError(f"Too few samples at {stamp(start)}")
    w = np.sin(np.pi * x / 10) ** 2
    centered = v - np.average(v, weights=w)
    power = abs(np.exp(-2j * np.pi * FREQ[:, None] * x) @ (w * centered)) ** 2
    return power, len(x), sum((v == 0) | (v == 1023))


def ratio(power, freq):
    distance = abs(FREQ - freq)
    return np.mean(power[distance <= 0.5]) / np.mean(power[(distance > 0.5) & (distance <= 1.5)])


def main(archive, check):
    t, y = data(archive)
    edges = np.searchsorted(t, np.arange(seconds("17:00:00"), seconds("18:05:00") + 1))
    means = np.array([np.mean(y[i:j]) if j > i else np.nan for i, j in pairwise(edges)])
    reference = np.nanmedian(means)
    print("Reference", reference)
    rows, summary = [], []
    for shift in (0, -2, -1, 1, 2):
        group = {}
        for label, starts in STARTS.items():
            group[label] = []
            for base in starts:
                start = seconds(base) + shift
                power, n, limits = spectrum(t, y, start)
                scores = [ratio(power, b) for b in BANDS.values()]
                i = start - seconds("17:00:00")
                scores.append(np.median(abs(means[i : i + 10] - reference)))
                group[label].append(scores)
                rows.append(
                    [
                        label,
                        base,
                        shift,
                        stamp(start),
                        n,
                        limits,
                        FREQ[np.argmax(power)],
                        *np.round(scores, 4),
                    ]
                )
        for phase, prefix in [("heat", ""), ("core", "core_")]:
            on, off = group[prefix + "running"], group[prefix + "off"]
            for i, name in enumerate([*BANDS, "offset"]):
                low = min(v[i] for v in on)
                high = max(v[i] for v in off)
                wins = sum(a[i] > b[i] for a in on for b in off)
                summary.append(
                    [phase, shift, name, round(low, 4), round(high, 4), wins, int(low > high)]
                )
    table(
        rows,
        "drill.csv",
        "label start_utc shift_s actual_utc samples limits strongest_hz rotation folded offset",
        check,
    )
    table(
        summary,
        "drill_bands.csv",
        "phase shift_s band min_running max_off wins_of_nine separates",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.archive, args.check)
