# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare three long-period seismic channels with the two Apollo 15 station checks."""

import argparse
import csv
import io
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ZERO = datetime(1971, 8, 1)
BEGIN, END = 12 * 3600 + 45 * 60, 18 * 3600 + 6 * 60
TARGETS = {
    "magnetometer_call": "17:08:31",
    "magnetic_peak": "17:09:28",
    "level_call": "17:10:43",
    "return_call": "17:28:30",
    "return_AT1": "17:28:48",
}
# Long words in the old-format JAXA PSE record contain three 10-bit fields.
LP_WORDS = [9, 11, 13, 25, 27, 29, 41, 43, 45, 57, 59, 61]
TAPE_WORDS = [
    1,
    2,
    3,
    4,
    6,
    8,
    9,
    10,
    11,
    12,
    13,
    14,
    16,
    18,
    20,
    22,
    24,
    25,
    26,
    27,
    28,
    29,
    30,
    32,
    33,
    34,
    35,
    36,
    37,
    38,
    40,
    41,
    42,
    43,
    44,
    45,
    46,
    48,
    50,
    52,
    54,
    57,
    58,
    59,
    60,
    61,
    62,
    64,
]


def stamp(sec):
    return (ZERO + timedelta(seconds=float(sec))).strftime("%H:%M:%S")


def frames(archive, *, unpack=False):
    sys.path.insert(0, str(archive))
    from commands import HADLEY, pse

    records = np.fromfile(pse.fetch(HADLEY), ">u4").reshape(-1, 4864)
    header = records[:, :4].view(">u2")
    if not np.all(header[:, [0, 1, 4, 5]] == [1, 15, 1971, 0]):
        raise ValueError("Unexpected deployment tape")
    raw = records[:, 4:].reshape(-1, 18)
    hi, lo, sync = raw[:, :3].T
    ms = (hi.astype(np.int64) << 4) + (lo >> 28) - ZERO.timetuple().tm_yday * 86400000
    rows = (ms >= BEGIN * 1000) & (ms < END * 1000)
    t = ms[rows] / 1000
    if np.any(np.diff(t) <= 0):
        raise ValueError("Unexpected timing order")
    errors = ((header[:, 7, None] >> np.arange(3)) & 1).reshape(-1).repeat(90)
    quality = np.array(
        [
            pse.invalid(int(flag), 0, int(h), int(l), int(s), int(word)) is None
            for flag, h, l, s, word in zip(errors[rows], hi[rows], lo[rows], sync[rows], raw[rows, 10])
        ]
    )
    fields = ((raw[rows, 2:, None] >> [22, 11, 0]) & 1023).reshape(len(t), 48)
    slot = (sync[rows] >> 1) & 127
    hk = fields[:, TAPE_WORDS.index(33)]
    cmd = fields[:, TAPE_WORDS.index(46)]
    ok = quality & (slot < 90) & (cmd <= 255)
    if unpack:
        return t, fields, slot, ok
    lp = fields[:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    for k in (23, 38):
        v = hk[ok & (slot == k)]
        print("Gain slot", k, len(v), v.min(), v.max())
    print(
        "Bad frames",
        [(float(s), int(f), int(h), int(v)) for s, f, h, v in zip(t[~ok], slot[~ok], hk[~ok], cmd[~ok])],
    )
    print(
        "Accepted PSE commands",
        [
            (float(s), f"{int(v // 2):03o}")
            for s, v in zip(t[ok], cmd[ok])
            if v % 2 == 1 and 51 <= v // 2 <= 67
        ],
    )
    return t, lp, ok


def windows(t, values, width, coverage):
    half = width // 2
    centers = np.arange(BEGIN + half, END - half + 1)
    first, last = np.searchsorted(t, [centers - half, centers + half])
    count = last - first
    medians = np.empty(len(centers))
    usable = np.zeros(len(centers), dtype=int)
    for i in range(0, len(centers), 1024):
        part = slice(i, i + 1024)
        ix = first[part, None] + np.arange(count[part].max())
        data = np.where(ix < last[part, None], values[np.minimum(ix, len(t) - 1)], np.nan)
        usable[part] = np.isfinite(data).sum(1)
        data[usable[part] == 0, 0] = 0
        medians[part] = np.nanmedian(data, axis=1)
    medians[usable < coverage * width * 53 / 32] = np.nan
    return centers, medians, usable


def leaders(centers, scores, width):
    remaining = np.isfinite(scores)
    for _ in range(5):
        i = np.argmax(np.where(remaining, scores, -np.inf))
        yield i
        remaining &= abs(centers - centers[i]) >= width


def table(rows, name, header, check):
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(header.split())
    out.writerows(rows)
    path = HERE / name
    if check:
        if path.read_text() != stream.getvalue():
            raise ValueError(f"{name} changed")
    else:
        path.write_text(stream.getvalue())


def main(archive, check):
    t, lp, good = frames(archive)
    clipped = np.any((lp == 0) | (lp == 1023), axis=(1, 2))
    clean = good.copy()
    for bad in t[~good]:
        clean &= abs(t - bad) > 10
    scores, peaks, timeline, clock, offsets = [], [], [], [], []
    rail = (lp == 0) | (lp == 1023)
    adjacent = ~(rail[:, 1:] | rail[:, :-1])
    count = adjacent.sum(axis=(1, 2))
    diff = np.diff(lp, axis=1)
    for name, width, delta, mask, coverage in [
        ("xyz", 60, diff, good, 0.90),
        ("xyz", 60, diff, good, 0.60),
        ("valid_pairs", 60, diff, good & (count >= 5), 0.90),
        ("xy", 60, diff[:, :, :2], good, 0.90),
        ("z", 60, diff[:, :, 2:], good, 0.90),
        ("xyz", 30, diff, good, 0.90),
        ("xyz", 90, diff, good, 0.90),
        ("xyz", 156, diff, good, 0.90),
        ("no_rails", 60, diff, good & ~clipped, 0.90),
        ("no_rails", 60, diff, good & ~clipped, 0.60),
        ("no_fault_10s", 60, diff, clean, 0.60),
        ("uncentered", 60, lp - 511, good, 0.90),
    ]:
        values = np.sqrt(np.mean(delta**2, axis=(1, 2)))
        if name == "valid_pairs":
            values = np.sqrt(((delta**2) * adjacent).sum((1, 2)) / np.maximum(count, 1))
        centers, y, n = windows(t, np.where(mask, values, np.nan), width, coverage)
        params = [name, width, coverage, int(np.isfinite(y).sum())]
        for j, i in enumerate(leaders(centers, y, width), 1):
            peaks.append([*params, j, stamp(centers[i]), n[i], round(y[i], 4)])
        for label, hms in TARGETS.items():
            instant = datetime.fromisoformat(f"1971-08-01T{hms}")
            i = np.searchsorted(centers, (instant - ZERO).total_seconds())
            result = (
                [round(y[i], 4), 1 + int(sum(y > y[i])), int(sum(y >= y[i]))]
                if np.isfinite(y[i])
                else [""] * 3
            )
            scores.append([*params, label, hms, n[i], *result])
        if width == 60:
            idx = np.nonzero(centers % 60 == 30)[0]
            accepted = y[idx][np.isfinite(y[idx])]
            for i in idx:
                sec = centers[i]
                lo, hi = np.searchsorted(t, [sec - 30, sec + 30])
                rails = int((good[lo:hi] & clipped[lo:hi]).sum())
                rank = (
                    [round(y[i], 4), 1 + int(np.sum(accepted > y[i]))] if np.isfinite(y[i]) else ["", ""]
                )
                clock.append([name, coverage, len(accepted), stamp(sec - 30), n[i], rails, *rank])
        if name == "xyz" and width == 60 and coverage == 0.9:
            for shift in range(60):
                idx = np.flatnonzero(((centers - 30) % 60 == shift) & np.isfinite(y))
                leaders_utc = centers[idx[np.argsort(-y[idx], kind="stable")[:3]]]
                row = [shift, len(idx), *map(stamp, leaders_utc)]
                for top in (2, 3):
                    visits = [
                        np.any((leaders_utc[:top] >= start) & (leaders_utc[:top] < start + 156))
                        for start in (61785, 62850)
                    ]
                    row.append(int(all(visits)))
                offsets.append(row)
            timeline = [
                [stamp(s), k, round(v, 4) if np.isfinite(v) else ""]
                for s, k, v in zip(centers, n, y)
                if 17 * 3600 <= s <= 17 * 3600 + 35 * 60 and s % 5 == 0
            ]
    base = "measure seconds coverage eligible "
    table(peaks, "motion_peaks.csv", base + "order center_utc frames median", check)
    table(scores, "motion_targets.csv", base + "event center_utc frames median rank_lo rank_hi", check)
    table(
        clock,
        "motion_minutes.csv",
        "measure coverage eligible start_utc frames rail_frames median rank",
        check,
    )
    table(
        offsets,
        "motion_offsets.csv",
        "shift eligible leader1_utc leader2_utc leader3_utc both_in_two both_in_three",
        check,
    )
    table(timeline, "motion_trace.csv", "center_utc frames median", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.archive, args.check)
