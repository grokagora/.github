"""Benchmark full and staged band searches on the same aligned waveforms."""

import argparse
import csv
import random
import time
import warnings
from datetime import timedelta

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from obspy import UTCDateTime, read

from agreement import STEP, THRESHOLD, coverage, required
from continuous_fetch import BEGIN, END, FOLDER, HERE
from earlier import FOLDER as EARLIER
from earlier import START
from learn import STATIONS, WIDTH, contrasts, extract
from prepare import aligned

CLOCK = time.perf_counter_ns


def chunk(path, start, end, tail):
    stream = read(str(path), format="MSEED") if path.stat().st_size else None
    size = int((end - start) / STEP)
    bins = np.full((len(tail) + size, 3, 180, WIDTH), np.nan, dtype="f")
    if len(tail):
        bins[: len(tail)] = tail
    for i in range(0, size, 24):
        epoch = UTCDateTime(start + i * STEP)
        section = stream.slice(epoch - 120, epoch + 43320) if stream else []
        offset = len(tail) + i
        for j, site in enumerate(STATIONS):
            blocks = aligned(section, site, epoch) if section else None
            if blocks is not None:
                bins[offset : offset + 24, j] = blocks.reshape(24, 180, WIDTH)
    return bins


def measure(blocks):
    values = extract(blocks.reshape(-1, WIDTH), "band").reshape(-1, 180)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanpercentile(values, [50], axis=1)[0]


def run(bins, eligible, carry, staged):
    # Centers can span two files. Retain the last 23 summaries and their read masks.
    cached = np.zeros((len(bins), 3), bool)
    summaries = np.full((len(bins), 3), np.nan)
    if carry:
        cached[:23], summaries[:23] = carry
    passing = eligible.copy()
    counts = []
    for j in range(3):
        active = passing if staged else eligible
        needed = required(active) & ~cached[:, j]
        counts.append(int(needed.sum()))
        if needed.any():
            summaries[needed, j] = measure(bins[needed, j])
            cached[needed, j] = True
        windows = sliding_window_view(summaries[:, j], 24)
        if active.any():
            passing[active] &= contrasts(windows[active], 0, 5) >= THRESHOLD
    return passing, (cached[-23:].copy(), summaries[-23:].copy()), counts


def benchmark(early, write, limit):
    start, stop, folder = (START, BEGIN, EARLIER) if early else (BEGIN, END, FOLDER)
    rng = random.Random(141516)
    rows = []
    matched = []
    tail = []
    carry = {False: None, True: None}
    while start < stop:
        end = min(start + timedelta(days=6), stop)
        path = folder / f"{start:%Y-%j}.mseed"
        before = CLOCK()
        bins = chunk(path, start, end, tail)
        counts = np.isfinite(bins[:, :, :, 0]).sum(axis=2)
        eligible = coverage(counts).all(axis=1)
        tail = bins[-23:].copy()
        shared = CLOCK() - before
        times, work, hits = {}, {}, {}
        order = rng.sample([False, True], 2)
        for staged in order:
            before = CLOCK()
            hits[staged], carry[staged], work[staged] = run(
                bins, eligible, carry[staged], staged
            )
            times[staged] = CLOCK() - before
        np.testing.assert_array_equal(hits[False], hits[True])
        for i in np.flatnonzero(hits[True]):
            offset = int(i) + (12 if not rows else -11)
            matched.append((start + STEP * offset).isoformat(timespec="minutes"))
        del bins
        rows.append(
            [
                path.name,
                int(order[0]),
                shared,
                times[False],
                times[True],
                int(eligible.sum()),
                int(hits[True].sum()),
                sum(work[False]),
                *work[True],
            ]
        )
        print(*rows[-1], flush=True)
        if limit and len(rows) == limit:
            return
        start = end
    total = np.array([r[2:] for r in rows]).sum(axis=0)
    print(total.tolist(), matched, flush=True)
    with (HERE / "band_cost.csv").open() as fp:
        expected = list(csv.reader(fp))[1 + int(early)]
    if total[3:].tolist() != [int(x) for x in expected[1:-1]]:
        raise ValueError("Measured cost and planned bin counts disagree")
    if write:
        name = "staged_early" if early else "staged_late"
        with (HERE / f"{name}.csv").open("w") as fp:
            writer = csv.writer(fp, lineterminator="\n")
            writer.writerow(
                [
                    "source",
                    "staged_first",
                    "shared",
                    "full",
                    "staged",
                    "centers",
                    "hits",
                    "full_bins",
                    "S14",
                    "S15",
                    "S16",
                ]
            )
            writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--early", action="store_true")
    parser.add_argument("--time", action="store_true")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    benchmark(args.early, args.time, args.limit)
