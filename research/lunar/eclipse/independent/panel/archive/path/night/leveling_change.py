"""Measure the transition between pulse patterns on September 22."""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from clock_io import save
from leveling_pattern import slopes
from leveling_phase import SP, boundaries, records
from scipy.signal import find_peaks

MIDNIGHT = datetime(1971, 9, 22)


def scan(a):
    t = a[:, 0]
    block = a[(t >= 3 * 3_600_000) & (t < 4 * 3_600_000)]
    if np.any(boundaries(block)) or np.any(block[:, 46] & 1):
        raise ValueError("Check telemetry gaps or command receipts")
    s = np.full((len(block), 32), -1)
    s[:, np.array(SP) // 2 - 1] = block[:, SP]
    d = slopes(s.ravel())
    summary = []
    for cut in (5, 8, 10, 12, 16):
        for distance in (28, 30, 36, 38):
            peaks = find_peaks(abs(d), height=cut, distance=distance)[0]
            signs = np.sign(d[peaks])
            mismatch = np.flatnonzero(signs[4:] != signs[:-4]) + 4
            i = mismatch[0]
            frame, slot = divmod(int(peaks[i] + 1), 32)
            when = MIDNIGHT + timedelta(milliseconds=int(block[frame, 0]), seconds=slot / 53)
            gaps = np.diff(peaks)
            summary.append(
                [
                    cut,
                    distance,
                    len(peaks),
                    len(mismatch),
                    i + 1,
                    when.isoformat(),
                    min(gaps),
                    max(gaps),
                ]
            )
            if (cut, distance) == (10, 36):
                yield from detail(block, d, peaks, i)
    save(
        "leveling_change.csv",
        "cut spacing pulses misses4 first_pulse approx_utc min_gap max_gap",
        summary,
    )


def detail(block, d, peaks, center):
    for j in range(center - 32, center + 33):
        k = peaks[j]
        frame, slot = divmod(int(k + 1), 32)
        row = block[frame]
        when = MIDNIGHT + timedelta(milliseconds=int(row[0]), seconds=slot / 53)
        yield [
            j + 1,
            j % 4,
            when.isoformat(),
            row[0],
            slot,
            k - peaks[j - 1],
            d[k],
            d[peaks[j - 4]],
            row[1],
            row[33],
            row[35],
            row[37],
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    a = np.array(sorted(records(args.cache / "pse.a15.1.53")), dtype=np.int64)
    save(
        "leveling_change_detail.csv",
        "pulse phase approx_utc frame_ms slot gap slope previous4 frame hk word35 word37",
        scan(a),
    )
