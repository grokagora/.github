"""Check the two Apollo 15 four-command heater tests in September 1977."""

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import HERE, VALID, by_receiver, frames, pooled, read, save

START = datetime(1976, 12, 31)


def commands(data):
    f = np.frombuffer(data, ">u4", offset=32).reshape(-1, 24)
    ok = (((f[:, 1] >> 21) & 7) == 2) & (f[:, 0] >> 31 == 0)
    ok &= ((f[:, 1] >> 17) & 1 == 1) & (f[:, 2] >> 8 == 0xE241D9)
    f = f[ok & (f[:, 17] >> 22 == 0o76 * 2 + 1)].astype(np.int64)
    return sorted(
        START + timedelta(milliseconds=int(ms)) for ms in ((f[:, 0] << 4) | (f[:, 1] >> 28))
    )


def scan(data):
    b = pooled(by_receiver(data))
    kept = b[b[:, 2] <= 8]
    blocks = []
    for rx in np.unique(data[:, 1]):
        r = np.unique(data[data[:, 1] == rx], axis=0)
        first = np.flatnonzero(np.isin(r[:, 0], kept[:, 0]) & ((r[:, 2] >> 1) == 1))
        blocks.append(r[first[:, None] + np.arange(90)])
    rows = np.vstack(blocks)
    rows = rows[np.argsort(rows[:, 0, 0])]
    if not np.array_equal(rows[:, 38, 0], kept[:, 5]):
        raise ValueError("Check scan alignment")
    d = np.diff(rows[:, :, 5:], axis=2)
    d[:, :, np.diff(VALID) != 2] = 0
    x = np.zeros((len(rows), 90, 32))
    x[:, :, VALID[:-1] // 2 - 1] = d
    p = abs(np.fft.rfft(x.reshape(len(rows), 2880), axis=1)) ** 2
    frac = p[:, 310:321].sum(axis=1) / p.sum(axis=1)
    return b, np.column_stack((kept, frac, rows[:, 67, 3], rows[:, 53, 3]))


def report(rows, start, times):
    def utc(ms):
        return (start + timedelta(milliseconds=float(ms))).isoformat(timespec="milliseconds")

    for t in times:
        ms = (t - start).total_seconds() * 1000
        left = rows[rows[:, 5] < ms][-1]
        right = rows[rows[:, 5] > ms][0]
        yield [
            t.isoformat(timespec="milliseconds"),
            utc(left[5]),
            int(left[3]),
            utc(right[5]),
            int(right[3]),
            int(right[4]),
        ]


def contrast(b, start, times):
    end = (times[-1] - start).total_seconds() * 1000
    for minutes in (10, 30, 60, 120):
        duration = minutes * 60000
        before = b[(b[:, 0] >= -duration) & (b[:, 0] + 54340 < 0)]
        after = b[(b[:, 0] >= end) & (b[:, 0] + 54340 < end + duration)]
        for label, a in [("before", before), ("after", after)]:
            if len(a):
                values = np.median(a[:, [1, 6, 4, 3, 7, 8]], axis=0)
                yield [start.date(), minutes, label, len(a), *np.round(values, 8)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root.parents[1]))
    import work

    cache = args.cache or root / ".raw"
    edges = []
    scores = []
    for row in read(HERE / "heater15_tapes.csv"):
        times = commands(work.load(row, cache))
        if len(times) != 4:
            raise ValueError(f"{row['file']} delivered {times}")
        start = times[0]
        row["utc"] = start.isoformat()
        b, clean = scan(frames(cache, row))
        edges.extend(report(b, start, times))
        scores.extend(contrast(clean, start, times))
    save(
        "heater15_commands.csv",
        ["command_utc", "prior_utc", "prior_al6", "next_utc", "next_al6", "next_dl07"],
        edges,
        args.check,
    )
    save(
        "heater15_windows.csv",
        ["date", "minutes", "side", "scans", "rms", "frac", "dl07", "al6", "al4", "al7"],
        scores,
        args.check,
    )


if __name__ == "__main__":
    main()
