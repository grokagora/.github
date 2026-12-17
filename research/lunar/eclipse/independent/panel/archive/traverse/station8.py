# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5", "scipy==1.18.1", "obspy==1.5.2"]
# ///
"""Compare two given Apollo 15 times at station 8 using the slot-adjusted SP rule."""

import argparse
import csv
from pathlib import Path

import numpy as np
from seismic import amplitude, sec, source, stamp

HERE = Path(__file__).resolve().parent


def contrasts(y, labels, n, band):
    first, last = sec(165515), sec(180508)
    b = np.lib.stride_tricks.sliding_window_view(y[first:last], n)
    m = np.where(np.isfinite(b).sum(axis=1) >= 0.8 * n, np.nanmean(b, axis=1), np.nan)
    diff = m[n:] - m[:-n]
    for t in labels:
        i = t - first - n
        yield [
            stamp(t),
            f"{band[0]}-{band[1]}",
            n,
            round(np.exp(m[i]), 4),
            round(np.exp(m[i + n]), 4),
            round(np.exp(diff[i]), 5),
            int((diff < diff[i]).sum()) + 1,
            int(np.isfinite(diff).sum()),
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    raw, idx, _, valid, _ = source(parser.parse_args().cache, "S15")
    with (HERE / "station8.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["utc", "band_hz", "seconds", "before", "after", "ratio", "fall_rank", "eligible"])
        for band in ((8, 23), (14, 23), (1.5, 23)):
            y = amplitude(raw, idx, valid, band)
            for n in (10, 30, 60):
                out.writerows(contrasts(y, (sec(171043), sec(172830)), n, band))
