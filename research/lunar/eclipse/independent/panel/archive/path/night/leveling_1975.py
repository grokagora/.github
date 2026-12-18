"""Apply the 1971 pulse finder to Apollo 15 on 16 November 1975."""

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from clock_io import save
from leveling_pattern import slopes
from leveling_replay import data
from scipy.signal import find_peaks

START = datetime(1975, 11, 16, 16, 55)


def nearest(t, ref):
    j = np.clip(np.searchsorted(ref, t), 1, len(ref) - 1)
    return np.where(abs(ref[j] - t) < abs(ref[j - 1] - t), j, j - 1)


def spans(pt, xt, x, yt, y):
    for i in np.flatnonzero(np.diff(pt) > 3):
        a, b = pt[i : i + 2]
        left, right = np.searchsorted(xt, [a, b])
        first, last = np.searchsorted(yt, [a, b])
        inside = x[left:right]
        yield [
            (START + timedelta(seconds=a)).isoformat(timespec="milliseconds"),
            (START + timedelta(seconds=b)).isoformat(timespec="milliseconds"),
            b - a,
            len(inside),
            x[left - 1],
            inside[0],
            inside[-1],
            x[right],
            np.sum(np.diff(inside) <= 0),
            y[first],
            y[last - 1],
        ]


def signatures(pt, q, x):
    # Compare overlapping groups, allowing an unknown starting phase.
    pos = np.sign(q)
    for label, select in [
        ("all", np.ones(len(x), dtype=bool)),
        ("low", x < 413),
        ("high", x > 608),
    ]:
        pair = select[1:] & select[:-1] & (np.diff(pt) <= 3)
        idx = np.flatnonzero(np.all(np.lib.stride_tricks.sliding_window_view(pair, 4), axis=1))
        quad = q[idx[:, None] + np.arange(4)]
        sign = np.sign(quad)
        # One positive is cyclically equivalent to --+-. Opposite halves give ++--.
        one = np.sum(sign > 0, axis=1) == 1
        two = np.all(sign[:, :2] == -sign[:, 2:], axis=1)
        aligned = quad[np.all(sign == [1, 1, -1, -1], axis=1)]
        medians = np.median(aligned, axis=0) if len(aligned) else [""] * 4
        yield [
            label,
            select.sum(),
            (q[select] > 0).sum(),
            np.median(np.diff(pt)[pair]) if pair.any() else "",
            len(idx),
            np.sum(pos[idx] == pos[idx + 4]),
            one.sum(),
            two.sum(),
            len(aligned),
            *medians,
        ]


def analyze(cache):
    times, n, (hk, w35, w37, cvw), sp = data(cache, "9.146", START, 81)
    t = np.array([(stamp - START).total_seconds() for stamp in times])
    on, off = np.flatnonzero(cvw == 2 * 0o70 + 1)
    (switch,) = np.flatnonzero(cvw == 2 * 0o101 + 1)
    d = slopes(sp.ravel())
    idx = find_peaks(abs(d), height=10, distance=36)[0]
    f, slot = np.divmod(idx + 1, 32)
    # Position words and SHZ endpoints share the nominal 106 word/s grid.
    seconds = t[f] + (1 + 2 * slot) / 106
    report = []
    for label, left, right in [("pre_filter", on, switch), ("post_filter", switch, off)]:
        take = (f >= left) & (f < right)
        pt = seconds[take]
        q = d[idx[take]]
        row = np.arange(len(t))
        scope = (row >= left) & (row < right)
        even = scope & (n % 2 == 0)
        odd = scope & (n % 2 == 1)
        xt = t[even] + 34 / 106
        x = w35[even]
        yt = t[even] + 36 / 106
        y = w37[even]
        for values in signatures(pt, q, x[nearest(pt, xt)]):
            report.append([label, *values])
        if label == "post_filter":
            continue
        save(
            "leveling_pauses.csv",
            "last_utc first_utc seconds samples x_before x_first x_last x_after non_increasing y_first y_last",
            spans(pt, xt, x, yt, y),
        )
        labels = []
        for name, clock, v in [("X", xt, x), ("Y", yt, y), ("Z", t[odd] + 34 / 106, w35[odd])]:
            dist = abs(clock - pt[nearest(clock, pt)])
            for lo, hi in [(406, 617), (413, 608), (416, 608), (420, 607)]:
                band = (v >= lo) & (v <= hi)
                for radius in (1, 1.5, 2):
                    pulse = dist <= radius
                    labels.append(
                        [
                            name,
                            lo,
                            hi,
                            radius,
                            band.sum(),
                            np.sum(band & pulse),
                            (~band).sum(),
                            np.sum(~band & pulse),
                        ]
                    )
        save(
            "leveling_band.csv",
            "axis low high radius inside inside_pulses outside outside_pulses",
            labels,
        )
        power = []
        for k in (1, 5, 8, 44, 24, 35, 39, 50, 53, 54, 68, 79, 80):
            samples = scope & (n == k)
            ts = t[samples] + 32 / 106
            val = hk[samples]
            near = abs(ts - pt[nearest(ts, pt)]) <= 1.5
            for side, sub in [("pulse", val[near]), ("quiet", val[~near])]:
                power.append([k, side, len(sub), np.min(sub), np.median(sub), np.max(sub)])
        save("leveling_hk.csv", "frame state n minimum median maximum", power)
    save(
        "leveling_signatures.csv",
        "period x pulses positive median_interval groups lag4_matches one_positive two_two aligned s1 s2 s3 s4",
        report,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--check", action="store_true")
    analyze(parser.parse_args().cache)
