"""Compare the Z feedback signal around September 22 thermal control changes."""

import argparse
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import HERE, rows, save
from leveling import DIGESTS
from leveling_phase import SP, boundaries, correlation, records

MIDNIGHT = datetime(1971, 9, 22)
LPZ = [13, 29, 45, 61]


def readings(part):
    s = np.full((len(part), 32), -1)
    s[:, np.array(SP) // 2 - 1] = part[:, SP]
    x = s.ravel()
    dx = np.diff(x)[(x[:-1] >= 0) & (x[1:] >= 0)]
    odd = part[part[:, 1] % 2 == 1]
    z = odd[:, 35]
    return np.median(z), np.sqrt(np.mean(dx**2)), correlation(x[189:], x[:-189])[0]


def switches(a):
    supplement = HERE / ".raw" / "cvtfp_15.csv"
    if sha256(supplement.read_bytes()).hexdigest() != DIGESTS[supplement.name]:
        raise ValueError(supplement.name)
    reference = {
        datetime.fromisoformat(r["date"].removesuffix("Z"))
        for r in rows(supplement)
        if r["command"] == "12" and r["MAP"] == "1" and r["date_error"] == r["data_error"] == "-"
    }
    reference = {t for t in reference if MIDNIGHT <= t < MIDNIGHT + timedelta(hours=18)}
    times = np.flatnonzero(a[:, 46] == (0o76 * 2 + 1))
    found = [MIDNIGHT + timedelta(milliseconds=int(a[i, 0])) for i in times]
    if sorted(reference) != found:
        raise ValueError("Heater command receipts disagree with published list")
    thermal = np.flatnonzero(a[:, 1] == 39)
    for i, stamp in zip(times, found, strict=True):
        block = a[i - 67 : i + 68]
        if len(block) != 135 or np.any(boundaries(block)):
            raise ValueError(f"Tape gap at {stamp}")
        nearby = [v for v in block[:, 46] if 0 < v < 255 and v % 2]
        prev = thermal[np.searchsorted(thermal, i) - 1]
        z = block[67:, LPZ].ravel()
        yield [
            stamp.isoformat(),
            len(nearby),
            a[prev, 33],
            round((a[i, 0] - a[prev, 0]) / 1000, 3),
            *readings(block[:50]),
            *readings(block[-50:]),
            np.sum(z == 0),
            np.sum(z == 1023),
        ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    a = np.array(sorted(records(args.cache / "pse.a15.1.53")), dtype=np.int64)
    save(
        "leveling_heater.csv",
        "utc receipts heater_before seconds_before z_before rms_before r189_before z_after rms_after r189_after lpz_low lpz_high",
        switches(a),
    )
