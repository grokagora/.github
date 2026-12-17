"""Align SHZ to each station's recorded clock and put all methods on the same grid."""

import argparse
import csv
import time

import numpy as np
from obspy import UTCDateTime, read

from fetch import CACHE, HERE, STATIONS, moons, path

RATE = 53
STEP = 10
WIDTH = RATE * STEP
BLOCKS = 4320


def pieces(stream, station, channel, epoch):
    times, values = [], []
    for tr in stream.select(station="S" + station, channel=channel):
        good = tr.data != -1
        times.append(tr.times(reftime=epoch)[good])
        values.append(tr.data[good])
    if not values:
        return None, None
    t, x = np.concatenate(times), np.concatenate(values)
    if not len(t):
        return None, None
    if np.any(np.diff(t) <= 0):
        t, keep = np.unique(t, return_index=True)
        x = x[keep]
    return t, x


def aligned(stream, station, epoch):
    clock, times = pieces(stream, station, "ATT", epoch)
    sensor, values = pieces(stream, station, "SHZ", epoch)
    if clock is None or sensor is None or min(len(clock), len(sensor)) < 2:
        return None
    utc = times - epoch.timestamp
    corrected = sensor + np.interp(sensor, clock, utc - clock)
    if np.any(np.diff(corrected) <= 0):
        return None
    grid = np.arange(WIDTH * BLOCKS) / RATE
    blocks = np.interp(grid, corrected, values).reshape(BLOCKS, WIDTH).astype("f")
    good = np.ones(BLOCKS, dtype=bool)
    for t, limit in ((corrected, 0.1), (utc, 2)):
        good &= (grid[::WIDTH] >= t[0]) & (grid[WIDTH - 1 :: WIDTH] <= t[-1])
        ix = np.flatnonzero(np.diff(t) > limit)
        changes = np.zeros(BLOCKS + 1, dtype=int)
        np.add.at(changes, np.clip(np.floor(t[ix] / STEP).astype(int), 0, BLOCKS), 1)
        np.add.at(changes, np.clip(np.floor(t[ix + 1] / STEP).astype(int) + 1, 0, BLOCKS), -1)
        good &= changes[:-1].cumsum() == 0
    good &= np.ptp(blocks, axis=1) > 0
    blocks[~good] = np.nan
    return blocks


def grid_path(t, station):
    return CACHE / f"{t:%Y-%j}-{station}.npy"


def prepare(part):
    for t, _ in moons(part):
        file = path(t)
        start = time.perf_counter()
        stream = read(str(file), format="MSEED") if file.stat().st_size else []
        epoch = UTCDateTime(t) - 21600
        out = []
        for station in STATIONS:
            blocks = aligned(stream, station, epoch) if stream else None
            if blocks is None:
                blocks = np.full((BLOCKS, WIDTH), np.nan, dtype="f")
            valid = np.isfinite(blocks[:, 0])
            inside = valid[1080:3240].sum()
            outside = valid.sum() - inside
            out.append((t.date(), station, inside, outside, int(min(inside, outside) >= 1080)))
            np.save(grid_path(t, station), blocks)
        print(t.date(), f"{time.perf_counter() - start:.4f}", sum(r[-1] for r in out), flush=True)
        yield from out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("train", "test"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    file = HERE / f"{args.part}_coverage.csv"
    output = [("day", "station", "inner", "outer", "eligible"), *prepare(args.part)]
    if args.check:
        with file.open() as source:
            if list(csv.reader(source)) != [list(map(str, r)) for r in output]:
                raise ValueError(f"{file.name} differs")
    else:
        with file.open("w") as dest:
            csv.writer(dest, lineterminator="\n").writerows(output)
