"""Decode the Apollo 15 position readings and power command echoes from the original PSE files."""

import argparse
import hashlib
import subprocess
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np
from clock_io import HERE, save

TAPES = {
    "1.1": "41b00f55bd2c45a27828a568573582d2c292794c0ea9c76230339f73ec78d295",
    "1.52": "cc317803d4155498fec842bfa1247414feefca931446b83201c2b0ab83436375",
    "1.53": "2bee6664d4b10fe1962ef9555db95a5c096990a830df3f4b24293a6516c3594c",
    "9.146": "4bb3604306dda624b034743b1dfa3f37bb4aeaaa0de2da7381791de9da845573",
}
WORDS = (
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
)
SP = [n for n in range(4, 65, 2) if n not in (24, 46, 56)]
WINDOWS = (
    ("1.52", "1971-09-21T16:55", 10),
    ("1.53", "1971-09-22T13:40", 21),
    ("1.53", "1971-09-22T15:34", 18),
    ("9.146", "1975-11-16T16:55", 81),
)


def data(cache, tape, start, duration, *, jitter_ms=15):
    path = cache / f"pse.a15.{tape}"
    if not path.exists():
        url = f"https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/{path.name}"
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "90", "--retry", "2", url, "-o", str(path)], check=True
        )
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != TAPES[tape]:
        raise ValueError(f"{path.name} checksum")
    epoch = datetime(start.year - 1, 12, 31)
    lower = round((start - epoch).total_seconds() * 1000)
    rec = np.frombuffer(raw, ">u2").reshape(-1, 9728)
    if not (rec[:, [0, 1, 4, 5]] == (1, 15, start.year, 0)).all():
        raise ValueError("Unexpected header")
    frame = rec[:, 8:].copy().view(">u4").reshape(-1, 18)
    ms = (frame[:, 0].astype(np.int64) << 4) + (frame[:, 1] >> 28)
    idx = np.flatnonzero((ms >= lower) & (ms < lower + 60000 * duration))
    f = frame[idx]
    ms = ms[idx]
    n = (f[:, 2] >> 1) & 127
    flags = rec[idx // 270, 7] & (1 << ((idx % 270) // 90))
    good = (flags == 0) & (((f[:, 1] >> 17) & 127) == 1) & (f[:, 2] >> 8 == 0xE241D9)
    if not good.all() or not (np.diff(n.astype(int)) % 90 == 1).all():
        raise ValueError(f"Bad frame or count at {start}")
    if not (np.abs(np.diff(ms) - 604) < jitter_ms).all():
        raise ValueError(f"Noncontinuous time at {start}")
    pos = np.array([WORDS.index(k) for k in (33, 35, 37, 46, *SP)])
    words = (f[:, 2 + pos // 3].astype(np.int64) >> (22 - pos % 3 * 11)) & 1023
    sp = np.full((len(n), 32), -1)
    sp[:, np.array(SP) // 2 - 1] = words[:, 4:]
    times = [epoch + timedelta(milliseconds=int(t)) for t in ms]
    return times, n, words[:, :4].T, sp


def rms(block):
    x = block.ravel()
    dx = np.diff(x)[(x[1:] >= 0) & (x[:-1] >= 0)]
    return round(np.sqrt(np.mean(dx**2)), 6)


def lag(block, k):
    x = block.ravel()
    u, v = x[k:], x[:-k]
    ok = (u >= 0) & (v >= 0)
    return round(np.corrcoef(u[ok], v[ok])[0, 1], 6)


def analyze(cache):
    spans, changes, levels, crossing, reply = [], [], [], [], []
    for tape, begin, minutes in WINDOWS:
        t, n, (hk, w35, w37, cvw), sp = data(cache, tape, datetime.fromisoformat(begin), minutes)
        accepted = np.flatnonzero((cvw < 255) & (cvw % 2 == 1))
        even = n % 2 == 0
        for i in accepted:
            code = int(cvw[i] >> 1)
            reply.append([t[i], f"{code:03o}"])
            if code not in (0o70, 0o72, 0o76, 0o101, 0o153):
                continue
            for side, j in (("before", i - 54), ("after", i + 5)):
                s = slice(j, j + 50)
                if len(sp[s]) != 50:
                    raise ValueError(t[i])
                pos = (w35[s][even[s]], w37[s][even[s]], w35[s][~even[s]], w37[s][~even[s]])
                medians = [np.median(x) for x in pos]
                changes.append([t[i], f"{code:03o}", side, t[j], rms(sp[s]), lag(sp[s], 189), *medians])
        for i in range(len(t)):
            outputs = [w35[i], w37[i], "", ""] if even[i] else ["", "", w35[i], w37[i]]
            levels.append([t[i], n[i], hk[i], *outputs, rms(sp[i])])
        if tape != "9.146":
            continue
        a, b = [i for i in accepted if cvw[i] == 2 * 0o70 + 1]
        for j in range(a + 5, b - 49, 50):
            s = slice(j, j + 50)
            r, k = max((lag(sp[s], k), k) for k in range(133, 266))
            spans.append([t[j], t[j + 49], rms(sp[s]), np.median(w35[s][even[s]]), r, k])
        k = np.flatnonzero(even & (np.arange(len(n)) >= a) & (np.arange(len(n)) < b))
        for left, right in pairwise(k):
            if (w35[left] <= 512) == (w35[right] <= 512):
                continue
            j = left - 8
            crossing.append([t[left], t[right], w35[left], w35[right], rms(sp[j : j + 17])])
    yield "commands", "frame_utc octal", reply
    yield "brackets", "frame_utc octal side start_utc rms r189 dl4_x dl5_y dl6_z dl7_temp", changes
    yield "position", "frame_utc frame word33 dl4_x dl5_y dl6_z dl7_temp rms", levels
    yield "x1975", "start_utc last_frame_utc rms x_median r_peak lag", spans
    yield "crossings", "first_utc second_utc x_first x_second rms_17frames", crossing


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    for name, fields, data_rows in analyze(args.cache):
        save(
            f"leveling_{name}.csv",
            fields,
            ([x.isoformat() if isinstance(x, datetime) else x for x in row] for row in data_rows),
        )


if __name__ == "__main__":
    main()
