"""Reconstruct the Apollo 16 short-period anomaly during the final cold test."""

import argparse
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from receivers import HERE, read, save

START = datetime(1977, 9, 1)
BASE = (START - datetime(1976, 12, 31)).days * 86400000
SLOTS = np.array([i for i in range(4, 65, 2) if i not in (46, 56)])
AT = [4, 28, 43, 58, 71]


def groups(data, base=BASE, half_width=None):
    f = np.frombuffer(data, ">u4", offset=32).reshape(-1, 24)
    ok = (((f[:, 1] >> 21) & 7) == 3) & (f[:, 0] >> 31 == 0)
    ok &= ((f[:, 1] >> 17) & 1 == 1) & (f[:, 2] >> 8 == 0xE241D9)
    f = f[ok].astype(np.int64)
    t = (f[:, 0] << 4 | f[:, 1] >> 28) - base
    if half_width is not None:
        good = (t >= -half_width) & (t < half_width)
        f, t = f[good], t[good]
    rx = f[:, 1] >> 24 & 15
    for station in np.unique(rx):
        indices = np.flatnonzero(rx == station)
        a = indices[np.argsort(t[indices])]
        bits = f[a, 2] & 255
        first = np.flatnonzero((bits >> 1) == 1)
        seq = first[first + 90 <= len(a), None] + np.arange(90)
        valid = (bits[seq] >> 1 == np.arange(1, 91) % 90).all(axis=1)
        valid &= ((bits[seq[:, :5]] & 1) == [1, 0, 0, 0, 1]).all(axis=1)
        dt = np.diff(t[a[seq]], axis=1)
        valid &= ((dt >= 590) & (dt <= 620)).all(axis=1)
        if valid.any():
            rows = a[seq[valid]]
            yield t[rows[:, 0]], station, f[rows]


def differences(words):
    position = SLOTS - 1
    v = (words[:, :, 2 + position // 3] >> (22 - 11 * (position % 3))) & 1023
    d = np.diff(v, axis=2)
    d[:, :, np.diff(SLOTS) != 2] = 0
    return d


def scan(t, station, words):
    d = differences(words)
    peak = np.max(abs(d), axis=(1, 2))
    valid = (peak > 0) & (peak <= 8)
    d = d[valid]
    rms = np.sqrt((d * d).sum(axis=(1, 2)) / (90 * 26))
    # Preserve the missing slots when estimating frequencies in the original sample clock.
    x = np.zeros((len(d), 90, 32))
    x[:, :, SLOTS[:-1] // 2 - 1] = d
    spec = abs(np.fft.rfft(x.reshape(len(d), 2880), axis=1)) ** 2
    k = spec[:, 1:].argmax(axis=1) + 1
    width = np.arange(310, 321)
    frac = spec[:, width].sum(axis=1) / spec.sum(axis=1)
    hk = words[valid, :, 12] & 1023
    dl07 = (words[valid, ::2, 14] >> 22) & 1023
    return np.column_stack(
        [
            t[valid],
            np.full(len(d), station),
            rms,
            k,
            frac,
            np.median(hk[:, np.array(AT) - 1], axis=1),
            np.median(dl07, axis=1),
            hk[:, 67],
            hk[:, 38],
            hk[:, 53],
            np.median(hk[:, [7, 55]], axis=1),
            spec[:, 315] / spec.sum(axis=1),
        ]
    )


def heater_blocks(words, heat):
    frames = np.concatenate(words)
    t = ((frames[:, 0] << 4) | (frames[:, 1] >> 28)) - BASE
    use = (t >= heat[0] - 600000) & (t < heat[-1] + 600000)
    frames, t = frames[use], t[use]
    order = t.argsort()
    t, frames = t[order], frames[order]
    if np.any(np.diff(t) < 590) or len(np.unique((frames[:, 1] >> 24) & 15)) != 1:
        raise ValueError("Check heater test frame order")
    for step in range(5):
        ix = np.flatnonzero(np.searchsorted(heat, t) == step)
        ix = ix[~np.isin(t[ix], heat)]
        blocks = ix[: len(ix) // 16 * 16].reshape(-1, 16)
        blocks = blocks[(np.diff(t[blocks], axis=1) <= 620).all(1)]
        d = differences(frames[blocks])
        x = np.zeros((len(blocks), 16, 32))
        x[:, :, SLOTS[:-1] // 2 - 1] = d
        p = abs(np.fft.rfft(x.reshape(-1, 512), axis=1)) ** 2
        total = p.sum(axis=1)
        for i, k in enumerate(blocks[:, 0]):
            utc = (START + timedelta(milliseconds=int(t[k]))).isoformat(timespec="milliseconds")
            peak = np.max(abs(d[i]))
            share = p[i, 55:58].sum() / total[i] if total[i] else 0
            yield [step, utc, peak, round(np.sqrt((d[i] ** 2).sum() / 416), 6), round(share, 6)]


def unique(chunks):
    b = np.vstack(chunks)
    b = b[np.argsort(b[:, 0])]
    close = np.diff(b[:, 0]) <= 1000
    return b[~(np.r_[close, False] | np.r_[False, close])]


FIELDS = [
    "utc",
    "scans",
    "ids",
    "rms",
    "peak_hz",
    "frac",
    "plate",
    "sensor",
    "al4",
    "al6",
    "al7",
    "ae5",
    "locked",
]


def summarize(utc, a):
    return [
        utc,
        len(a),
        len(np.unique(a[:, 1])),
        round(np.median(a[:, 2]), 5),
        round(np.median(a[:, 3]) * 53 / 2880, 5),
        round(np.median(a[:, 4]), 6),
        *np.median(a[:, 5:11], axis=0),
        round(np.median(a[:, 11]), 6),
    ]


def hourly(b):
    hour = (b[:, 0] // 3600000).astype(int)
    for i in np.unique(hour):
        yield summarize((START + timedelta(hours=int(i))).isoformat(), b[hour == i])


def compare_tapes(root, cache):
    import work

    dates = defaultdict(list)
    for src in read(root / "gain_tapes.csv"):
        if not src["file"].startswith("wtns/") or "3" not in src["active"]:
            continue
        dt = datetime.fromisoformat(src["utc"])
        center = int((dt - datetime(dt.year - 1, 12, 31)).total_seconds() * 1000)
        data = work.load(src, cache)
        dates[src["utc"]].extend(scan(*b) for b in groups(data, center, 10800000))
    for label, parts in dates.items():
        if parts:
            yield summarize(label, unique(parts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--event-cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path[:0] = [str(root), str(root.parents[1])]
    import work

    chunks = []
    commands = defaultdict(list)
    heat_frames = []
    cache = args.cache or root / ".raw"
    tests = {"wtns/wtn.20.20": [0o22], "wtns/wtn.20.32": [0o65, 0o66, 0o76]}
    for src in read(HERE / "cold_tapes.csv"):
        data = work.load(src, args.event_cache or cache)
        for t, rx, f in groups(data):
            if src["file"] == "wtns/wtn.20.32":
                heat_frames.append(f.reshape(-1, 24))
            for code in tests.get(src["file"], []):
                matched = f[(f[:, :, 17] >> 22) == code * 2 + 1]
                ms = (matched[:, 0] << 4 | matched[:, 1] >> 28) - BASE
                commands[code].extend(ms.tolist())
            chunks.append(scan(t, rx, f))
    command, heat = commands[0o22], sorted(commands[0o76])
    events = sorted((t, code) for code, times in commands.items() for t in times)
    save(
        "cold_commands.csv",
        ["utc", "octal"],
        (
            ((START + timedelta(milliseconds=t)).isoformat(timespec="milliseconds"), f"{code:03o}")
            for t, code in events
        ),
        args.check,
    )
    b = unique(chunks)
    save("cold_hours.csv", FIELDS, hourly(b), args.check)
    if len(heat) != 4:
        raise ValueError(f"Check September 16 command count: {len(heat)}")
    save(
        "cold_short.csv",
        ["commands", "utc", "jump", "rms", "frac"],
        heater_blocks(heat_frames, heat),
        args.check,
    )
    rows = []
    for a in b[(b[:, 0] >= heat[0] - 600000) & (b[:, 0] < heat[-1] + 600000)]:
        state = int(np.searchsorted(heat, a[0], side="right"))
        if state < 4 and a[0] + 54340 >= heat[state]:
            continue
        label = (START + timedelta(milliseconds=a[0])).isoformat(timespec="milliseconds")
        rows.append([state, *summarize(label, a[None, :])])
    save("cold_heater.csv", ["commands", *FIELDS], rows, args.check)
    if len(command) != 1:
        raise ValueError(f"Check September 7 command count: {len(command)}")
    ms = command[0]
    rows = []
    for hour in [-6, -1, 0, 1, 6, 12, 18, 24, 30, 36]:
        start = ms + hour * 3600000
        use = (b[:, 0] >= start) & (b[:, 0] + 54340 < start + 3600000)
        if use.any():
            rows.append(
                [
                    hour,
                    *summarize(
                        (START + timedelta(milliseconds=start)).isoformat(timespec="milliseconds"),
                        b[use],
                    ),
                ]
            )
    save("cold_switch.csv", ["hours_from_022", *FIELDS], rows, args.check)
    save("cold_controls.csv", FIELDS, compare_tapes(root, cache), args.check)


if __name__ == "__main__":
    main()
