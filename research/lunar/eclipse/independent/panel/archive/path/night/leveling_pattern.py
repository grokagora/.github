"""Count signed pulses on the original SHZ slot grid without filling missing samples."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import save
from leveling_phase import SP, boundaries, records
from obspy import read
from scipy.signal import find_peaks


def slopes(x):
    delta = (x[2:].astype(float) - x[:-2]) / 2
    delta[(x[2:] < 0) | (x[:-2] < 0)] = 0
    return delta


def summary(label, d, cut, distance):
    peaks = find_peaks(abs(d), height=cut, distance=distance)[0]
    heights = d[peaks]
    sign = np.sign(heights)
    pattern = "".join("+" if v > 0 else "-" for v in sign[:4])
    misses = [np.sum(sign[k:] != sign[:-k]) for k in range(1, 5)]
    gaps = np.diff(peaks)
    span = peaks[4:] - peaks[:-4]
    return [
        label,
        cut,
        distance,
        len(peaks),
        pattern,
        *misses,
        gaps.min(),
        np.median(gaps),
        gaps.max(),
        np.median(span[:8]),
        np.median(span[-8:]),
        *[np.median(heights[j::4]) for j in range(4)],
    ]


def cases(cache, xa):
    if (
        sha256(xa.read_bytes()).hexdigest()
        != "1a016b5868a1aba671b30c1d90cb876eec75a8317c21c804adcb690fc21d53f6"
    ):
        raise ValueError(xa.name)
    (tr,) = read(str(xa), format="MSEED")
    yield "xa_hour", slopes(tr.data)
    a = np.array(sorted(records(cache / "pse.a15.1.53")), dtype=np.int64)
    for stamp in [50253299, 61879514]:
        i = np.searchsorted(a[:, 0], stamp)
        if a[i, 0] != stamp or a[i, 46] != 125:
            raise ValueError(f"No 076 at {stamp}")
        for guard in (0, 4):
            block = a[i - 298 - guard : i - guard]
            if np.any(boundaries(block)):
                raise ValueError(f"Tape gap before {stamp}")
            samples = np.full((len(block), 32), -1)
            samples[:, np.array(SP) // 2 - 1] = block[:, SP]
            yield f"{stamp}_guard{guard}", slopes(samples.ravel())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--xa", type=Path, default=Path(".raw/clock/1971-265-11.mseed"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save(
        "leveling_pattern.csv",
        "case cut spacing peaks signs misses1 misses2 misses3 misses4 min_gap median_gap max_gap first_four_span last_four_span phase1 phase2 phase3 phase4",
        (
            summary(label, d, cut, spacing)
            for label, d in cases(args.cache, args.xa)
            for cut in (8, 10, 12, 16)
            for spacing in (24, 30, 36)
        ),
    )
