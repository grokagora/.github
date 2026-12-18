"""Check which telemetry channels carry the September 22 rhythm."""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import save
from leveling import TAPES, commands
from obspy.io.alsep.pse.parser import parse_pse_frame_to_alsep_words

DAY = 265 * 86_400_000
TRAIN = 4 * 3_600_000
SPLIT = 9 * 3_600_000
END = (13 * 60 + 53) * 60_000
SP = [k for k in range(2, 65, 2) if k not in (2, 24, 46, 56)]
LPX = [9, 25, 41, 57]


def records(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != TAPES[path.name][1]:
        raise ValueError(path.name)
    pse = commands.pse
    for pos in range(0, len(raw), 19456):
        flags = pse.HEADER.unpack_from(raw, pos)[-1]
        chunk = memoryview(raw)[pos + 16 : pos + 19456]
        for j, (hi, lo, sync, hk) in enumerate(pse.FORMATS[0].iter_unpack(chunk)):
            if pse.invalid(flags, j, hi, lo, sync, 0):
                continue
            ms = ((hi << 4) + (lo >> 28)) - DAY
            if 0 <= ms < 18 * 3_600_000:
                w = parse_pse_frame_to_alsep_words(bytes(chunk[72 * j : 72 * (j + 1)]), True)
                yield [ms, (sync >> 1) & 127, *(q if q is not None else -1 for q in w[2:])]


def boundaries(a):
    dt = np.diff(a[:, 0])
    clean = (dt > 590) & (dt < 620) & (np.diff(a[:, 1]) % 90 == 1)
    return np.r_[0, np.cumsum(~clean)]


def phase(a):
    # The 37-frame window spans just over six cycles. Skip reserved slots.
    slots = np.arange(len(a))[:, None] * 32 + np.array(SP) // 2 - 1
    carrier = np.exp(-2j * np.pi * slots / 189)
    z = np.sum((a[:, SP] - 505) * carrier, axis=1)
    ref = np.convolve(z, np.ones(37), mode="valid") * carrier[18:-18, 0].conj()
    angle = np.outer(np.angle(ref), np.arange(1, 5))
    return np.column_stack((np.cos(angle), np.sin(angle)))


def changes(a):
    cuts = boundaries(a)
    x = phase(a)
    clean = cuts[36:] == cuts[:-36]
    a = a[18:-18]
    cuts = cuts[18:-18]
    channels = [
        ("X", 35, 2, 0),
        ("Y", 37, 2, 0),
        ("Z", 35, 2, 1),
        ("Temp", 37, 2, 1),
        ("AE5_8", 33, 90, 8),
        ("AE5_44", 33, 90, 44),
        ("AE3", 33, 90, 1),
        ("AE4", 33, 90, 5),
        ("AE8", 33, 90, 35),
        ("AE9", 33, 90, 50),
        ("AE11", 33, 90, 79),
        ("AE12", 33, 90, 80),
    ]
    for name, word, step, offset in channels:
        take = (
            clean[step:] & clean[:-step] & (cuts[step:] == cuts[:-step]) & (a[step:, 1] % step == offset)
        )
        if word == 33:
            take &= (a[step:, 33] <= 255) & (a[:-step, 33] <= 255)
        yield name, (x[step:] - x[:-step])[take], (a[step:, word] - a[:-step, word])[take]


def test(a):
    t = a[:, 0]
    train = changes(a[(t >= TRAIN) & (t < SPLIT)])
    later = changes(a[(t >= SPLIT) & (t < END)])
    for (name, x, y), (channel, z, v) in zip(train, later, strict=True):
        if name != channel:
            raise ValueError(name)
        for limit in (None, 30):
            b = np.clip(y, -limit, limit) if limit else y
            obs = np.clip(v, -limit, limit) if limit else v
            beta = np.linalg.lstsq(x, b, rcond=None)[0]
            residual = obs - z @ beta
            gain = 1 - np.sum(residual**2) / np.sum(obs.astype(float) ** 2) if np.any(obs) else ""
            yield [
                name,
                limit or "",
                len(y),
                len(v),
                np.sum(b != y),
                np.sum(obs != v),
                np.sqrt(np.mean(obs.astype(float) ** 2)),
                np.sqrt(np.mean(residual**2)),
                gain,
            ]


def correlation(x, y):
    good = (x >= 0) & (y >= 0)
    return np.corrcoef(x[good], y[good])[0, 1], int(good.sum())


def rail(a):
    # Find the longest run of complete X frames at the lower rail before the Z commands.
    b = a[a[:, 0] < END]
    clipped = np.all(b[:, LPX] == 0, axis=1)
    starts, ends = np.flatnonzero(np.diff(np.r_[False, clipped, False])).reshape(-1, 2).T
    i = starts[np.argmax(ends - starts)]
    samples = b[i:, LPX].ravel()
    length = int(np.flatnonzero(samples != 0)[0])
    n = 40 * 32
    part = b[i - 102 : i + 102]
    if np.any(boundaries(part)) or not np.all(clipped[i : i + 41]):
        raise ValueError("Check continuity around the X rail")
    signal = np.full((len(part), 32), -1)
    signal[:, np.array(SP) // 2 - 1] = part[:, SP]
    s = signal.ravel()
    train = s[: 100 * 32]
    start = 103 * 32
    center = s[start : start + n]
    for lo, hi in [(133, 265), (266, 530), (n + 1, n + 265)]:
        r, pairs, lag = max((*correlation(train[lag:], train[:-lag]), lag) for lag in range(lo, hi + 1))
        if lag < n:
            yield [
                b[i, 0],
                length,
                lo,
                hi,
                r,
                pairs,
                lag,
                "during",
                *correlation(center[lag:], center[:-lag]),
            ]
        else:
            for label, sign in [("before", -1), ("after", 1)]:
                j = start + sign * lag
                yield [
                    b[i, 0],
                    length,
                    lo,
                    hi,
                    r,
                    pairs,
                    lag,
                    label,
                    *correlation(center, s[j : j + n]),
                ]


def shifts(a):
    # Use half-minute medians clear of transients, with each side at least ten seconds away.
    for label, stamp in [
        ("X_rail", 4291852),
        ("Z_first", 49998508),
        ("Z_second", 50178432),
        ("heater", 50253299),
        ("X_shift", 56549422),
        ("X_off", 56628516),
    ]:
        i = np.searchsorted(a[:, 0], stamp)
        if a[i, 0] != stamp:
            raise ValueError(f"Missing telemetry for {label}")
        block = a[i - 67 : i + 68]
        if np.any(boundaries(block)):
            raise ValueError(f"Discontinuity at {label}")
        accepted = [f"{v >> 1:03o}" for v in block[:, 46] if 0 < v < 255 and v % 2]
        for side, part in [("before", block[:50]), ("after", block[-50:])]:
            even = part[part[:, 1] % 2 == 0]
            odd = part[part[:, 1] % 2 == 1]
            yield [
                label,
                stamp,
                " ".join(accepted),
                side,
                *[np.median(v) for v in (even[:, 35], even[:, 37], odd[:, 35], odd[:, 37])],
                np.ptp(even[:, 35]),
                np.ptp(odd[:, 35]),
            ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = np.array(sorted(records(args.cache / "pse.a15.1.53")), dtype=np.int64)
    save(
        "leveling_phase.csv",
        "channel clip train later clipped_train clipped_later baseline_rms residual_rms fraction",
        test(data),
    )
    save(
        "leveling_rail.csv",
        "start_ms zero_samples low high previous_r previous_pairs lag comparison r pairs",
        rail(data),
    )
    save("leveling_shifts.csv", "event start_ms commands side x y z temp x_span z_span", shifts(data))
