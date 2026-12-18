"""Test whether SHZ slope polarity follows the side of the fine-level error band."""

import argparse
from pathlib import Path

import numpy as np
from clock_io import save
from leveling_1975 import START, nearest
from leveling_pattern import slopes
from leveling_replay import data
from scipy.signal import find_peaks


def analyze(cache):
    times, n, (_, w35, _, cvw), sp = data(cache, "9.146", START, 81)
    t = np.array([(stamp - START).total_seconds() for stamp in times])
    on, off = np.flatnonzero(cvw == 2 * 0o70 + 1)
    (switch,) = np.flatnonzero(cvw == 2 * 0o101 + 1)
    raw = sp.ravel()
    d = slopes(raw)
    peaks = find_peaks(abs(d), height=10, distance=36)[0]
    f, slot = np.divmod(peaks + 1, 32)
    pt = t[f] + (1 + 2 * slot) / 106
    even = n % 2 == 0
    pos = w35[even][nearest(pt, t[even] + 34 / 106)]
    pre = (f >= on) & (f < switch)
    post = (f >= switch) & (f < off)
    rows = []
    for threshold in (10, 40):
        for label, period, side in [
            ("pre_high", pre, pos > 608),
            ("pre_low", pre, pos < 413),
            ("post_high", post, pos > 608),
        ]:
            idx = peaks[period & side & (abs(d[peaks]) >= threshold)]
            q = d[idx]
            wave = raw[idx[:, None] + 1 + np.arange(-16, 25)].astype(float)
            wave[wave < 0] = np.nan
            baseline = np.nanmedian(wave[:, :8], axis=1)
            shape = np.nanmedian((wave - baseline[:, None]) / q[:, None], axis=0)
            if label == "pre_high":
                reference = shape
            rows.append(
                [
                    threshold,
                    label,
                    len(q),
                    (q > 0).sum(),
                    (q < 0).sum(),
                    np.corrcoef(reference, shape)[0, 1],
                ]
            )
    save("leveling_polarity.csv", "threshold sample pulses positive negative r_pre_high", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--check", action="store_true")
    analyze(parser.parse_args().cache)
