# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare short-period motion during two spoken exchanges to both neighboring intervals."""

import argparse
from functools import lru_cache
from pathlib import Path

import numpy as np
from motion import BEGIN, END, HERE, LP_WORDS, TAPE_WORDS, frames, stamp, table

T1, T2 = 17 * 3600 + 10 * 60 + 43, 17 * 3600 + 28 * 60 + 30
LOCAL = (16 * 3600 + 55 * 60 + 15, 18 * 3600 + 5 * 60 + 8)
SP_WORDS = [i for i in range(4, 65, 2) if i not in (24, 46, 56)]


def measures(archive):
    t, fields, slot, ok = frames(archive, unpack=True)
    sp = fields[:, [TAPE_WORDS.index(i) for i in SP_WORDS]]
    lp = fields[:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    hk = fields[:, TAPE_WORDS.index(33)]
    cmd = fields[:, TAPE_WORDS.index(46)]
    changes = t[ok & (cmd == 2 * 0o67 + 1)]
    print("SP gain changes", changes)
    local = ok & (slot == 68) & (t >= 17 * 3600) & (t < LOCAL[1])
    print("AL4 after 17:00", np.unique(hk[local], return_counts=True))
    delta = np.diff(sp, axis=1)[:, np.diff(SP_WORDS) == 2]
    rails = np.any((sp == 0) | (sp == 1023), axis=1)
    clean = ok.copy()
    trim = ok.copy()
    for bad in t[~ok]:
        clean &= abs(t - bad) > 10
        trim &= abs(t - bad) > 5
    rms = np.sqrt(np.mean(delta**2, axis=1))
    horizontal = np.sqrt(np.mean(np.diff(lp[:, :, :2], axis=1) ** 2, axis=(1, 2)))
    return (
        t,
        changes,
        {
            "SP": np.where(ok, rms, np.nan),
            "SP_no_rails": np.where(ok & ~rails, rms, np.nan),
            "SP_clean10": np.where(clean, rms, np.nan),
            "SP_clean5": np.where(trim, rms, np.nan),
            "SP_mad": np.where(ok, np.median(abs(delta), axis=1), np.nan),
            "SP_sd": np.where(ok, np.std(sp, axis=1), np.nan),
            "LP_xy": np.where(ok, horizontal, np.nan),
        },
    )


def scan(t, values, starts, width, coverage):
    first, last = np.searchsorted(t, [starts, starts + width])
    ix = first[:, None] + np.arange(max(last - first))
    data = np.where(ix < last[:, None], values[np.minimum(ix, len(t) - 1)], np.nan)
    count = np.isfinite(data).sum(1)
    data[count == 0, 0] = 0
    median = np.nanmedian(data, axis=1)
    median[count < coverage * width * 53 / 32] = np.nan
    return median, count


def main(archive, check):
    t, changes, values = measures(archive)
    offsets = np.arange(BEGIN - T2, END - T1)
    zero = np.searchsorted(offsets, 0)

    @lru_cache(maxsize=32)
    def contrast(method, start, width, coverage):
        starts = start + offsets
        med, counts = scan(t, values[method], starts, width, coverage)
        segments = np.column_stack([np.roll(med, width), med, np.roll(med, -width)])
        before, during, after = segments.T
        score = during / np.minimum(before, after)
        valid = (starts >= BEGIN + width) & (starts <= END - 2 * width)
        for change in changes:
            valid &= (change < starts - width) | (change >= starts + 2 * width)
        score[~valid] = np.nan
        return score, segments[zero], counts[zero + np.array([-width, 0, width])]

    rows, details, trace = [], [], []
    base = [("SP", 20, 36, 0, 0.8), ("SP", 20, 36, 0, 0.9)]
    varying = [
        ("SP", d, e, 0, 0.8)
        for d, e in [
            (17, 33),
            (23, 39),
            (20, 31),
            (20, 40),
            (20, 42),
            (20, 45),
            (20, 20),
            (25, 25),
            (30, 30),
            (36, 36),
        ]
    ]
    other = [
        (m, 20, 36, 0, {"SP_clean10": 0.4, "SP_clean5": 0.6}.get(m, 0.8)) for m in values if m != "SP"
    ]
    centered = [(m, 10, 10, -5, 0.8) for m in ("SP", "LP_xy")]
    for method, w1, w2, shift, coverage in base + varying + other + centered:
        x = T1 + shift
        y = T2 + shift
        a, first, n1 = contrast(method, x, w1, coverage)
        b, second, n2 = contrast(method, y, w2, coverage)
        score = np.maximum(a, b)
        params = [method, w1, w2, shift, coverage]
        if not np.isfinite(score[zero]):
            raise ValueError(f"No target {params}")
        for start, width, q, med, n in [(x, w1, a, first, n1), (y, w2, b, second, n2)]:
            details.append(
                [
                    *params,
                    stamp(start),
                    stamp(start + width),
                    *n,
                    *np.round(med, 4),
                    round(q[zero], 5),
                ]
            )
        for area, lo, hi in [("full", BEGIN, END), ("local", *LOCAL)]:
            valid = np.isfinite(score) & (x + offsets - w1 >= lo) & (y + offsets + 2 * w2 <= hi)
            eligible = score[valid]
            best = offsets[valid][np.argmin(eligible)]
            rows.append(
                [
                    *params,
                    area,
                    len(eligible),
                    round(score[zero], 5),
                    1 + sum(eligible < score[zero]),
                    sum(eligible <= score[zero]),
                    best,
                ]
            )
        if tuple(params) == base[0]:
            order = np.argsort(np.where(np.isfinite(score), score, np.inf))[:10]
            near = np.flatnonzero(abs(offsets) <= 10)
            for i in sorted(set(order) | set(near)):
                trace.append(
                    [
                        offsets[i],
                        stamp(x + offsets[i]),
                        stamp(y + offsets[i]),
                        *np.round([a[i], b[i], score[i]], 5),
                        1 + sum(score < score[i]),
                    ]
                )
    for start in [17 * 3600 + 8 * 60 + 31, 17 * 3600 + 9 * 60 + 28]:
        q, med, n = contrast("SP", start, 20, 0.8)
        details.append(
            [
                "SP_control",
                20,
                "",
                0,
                0.8,
                stamp(start),
                stamp(start + 20),
                *n,
                *np.round(med, 4),
                round(q[zero], 5),
            ]
        )
    keys = "method first_s second_s shift_s coverage "
    table(rows, "pause_ranks.csv", keys + "area eligible ratio rank_lo rank_hi best_offset_s", check)
    table(
        details,
        "pause_inputs.csv",
        keys + "start_utc end_utc n_before n_during n_after before during after ratio",
        check,
    )
    table(
        trace,
        "pause_offsets.csv",
        "offset_s first_utc second_utc first_ratio second_ratio ratio rank_lo",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.archive, args.check)
