"""Measure the shared lower band during Apollo 15's September 1974 heater failure."""

import argparse
from datetime import datetime
from hashlib import md5
from pathlib import Path

import numpy as np
from clock_io import rows, save
from coherence import BANDS, coefficients, cross
from receivers import PSE, VALID

WORDS = [word for group in PSE for word in group]
POS = np.array([WORDS.index(k) for k in (37, 13, 29, 45, 61, *VALID)])


def frames(cache, row):
    path = cache / Path(row["file"]).name
    raw = path.read_bytes()
    if md5(raw).hexdigest() != row["md5"]:
        raise ValueError(f"{path.name} digest")
    rec = np.frombuffer(raw, ">u2").reshape(-1, 9728)
    if not (rec[:, [0, 1, 4, 5]] == (1, 15, 1974, 0)).all():
        raise ValueError(f"Unexpected tape header in {path.name}")
    f = rec[:, 8:].copy().view(">u4").reshape(-1, 18)
    day = datetime.fromisoformat(row["begin"]).timetuple().tm_yday
    ms = ((f[:, 0].astype(np.int64) << 4) | (f[:, 1] >> 28)) - day * 86400000
    flags = ((rec[:, 7, None] >> np.arange(3)) & 1).flatten()
    good = (np.repeat(flags, 90) == 0) & (((f[:, 1] >> 17) & 127) == 1)
    good &= (f[:, 2] >> 8 == 0xE241D9) & (ms >= 0) & (ms < 86400000)
    # Discard ambiguous time tags rather than selecting one of two receptions.
    times, idx, count = np.unique(ms[good], return_index=True, return_counts=True)
    f = f[good][idx[count == 1]].astype(np.int64)
    values = (f[:, 2 + POS // 3] >> (22 - 11 * (POS % 3))) & 1023
    return np.column_stack((times[count == 1], (f[:, 2] >> 1) & 127, values))


def samples(cache, row):
    tape = frames(cache, row)
    n = len(tape) // 16
    block = tape[: 16 * n].reshape(n, 16, -1)
    dt = np.diff(block[:, :, 0])
    joint = ((dt >= 590) & (dt <= 620) & (np.diff(block[:, :, 1]) % 90 == 1)).all(1)
    s = np.full((n, 16, 32), -1.0)
    s[:, :, VALID // 2 - 1] = block[:, :, 7:]
    s = s.reshape(n, 512)
    d = np.diff(s)
    d[(s[:, 1:] < 0) | (s[:, :-1] < 0)] = 0
    m = block[:, :, 3:7].reshape(n, 64).astype(float)
    joint &= (abs(d).max(1) <= 8) & (abs(np.diff(m)).max(1) <= 8)
    temp = np.where(block[:, :, 1] % 2, block[:, :, 2], np.nan)
    u, v = coefficients(s), coefficients(m)
    for hour in range(24):
        keep = joint & (block[:, 0, 0] // 3600000 == hour)
        if keep.sum() < 150:
            continue
        paired, shift = cross(u[keep], v[keep])
        k = BANDS["low"]
        yield [
            f"{row['begin'][:10]}T{hour:02d}:00:00",
            keep.sum(),
            np.nanmedian(temp[keep]),
            (abs(paired[k]) ** 2).mean(),
            (abs(shift[k]) ** 2).mean(),
            abs(paired[2]),
            np.angle(paired[2]),
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save(
        Path(__file__).resolve().with_name("heater_coherence.csv"),
        "utc blocks temperature coherence shifted magnitude_bin2 phase_bin2",
        (v for r in rows("heater_tapes.csv") for v in samples(args.cache, r)),
    )
