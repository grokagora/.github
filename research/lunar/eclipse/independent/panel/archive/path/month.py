"""Look for similar interruptions in the first four full weeks of Apollo 15 magnetometry."""

import argparse
import csv
from datetime import datetime, timedelta

import numpy as np

from continuity import STEP, commands, frames, save
from field import DAY, EPOCH_MS, HERE, STEP_US, VECTORS, blocks, six, utc

SPAN = 28 * 86400
ROW = 4542


def decode(name, digest):
    source = VECTORS[0], name, digest
    chunks = []
    lost = []
    for block in blocks(HERE / ".raw/month", source, filename=name):
        seq = six(block[2:6]) & 0x7FFFFF
        if seq == len(chunks) + 3:
            lost.append(seq - 1)
            chunks.append(b"\xff" * 2748)
        if seq != len(chunks) + 2 or (chunks and len(chunks[-1]) != 2748):
            raise ValueError(f"Bad block sequence in {name}")
        chunks.append(block[12:])
    # All ten start partway through a record and end with a filler record of nines.
    data = b"".join(chunks)[1842:]
    if len(data) % ROW != ROW - 6 or data[-ROW + 6 : -12].count(b"\x09") < 4500:
        raise ValueError(f"Unexpected final record in {name}")
    rows = np.frombuffer(data[: 6 - ROW], np.uint8).reshape(-1, ROW)
    complete = np.max(rows, axis=1) <= 63
    if np.any((rows > 63) & (rows != 255)):
        raise ValueError(f"Invalid six-bit data in {name}")
    kept = np.flatnonzero(complete)
    rows = rows[kept]
    if not (
        (rows[:, 1536:1542] == [0, 3, 63, 0, 0, 0]).all()
        and (rows[:, 3078:3084] == [0, 3, 49, 0, 0, 3]).all()
    ):
        raise ValueError(f"Unexpected control words in {name}")
    ms = rows[:, :6].astype(np.int64) @ [64**j for j in range(5, -1, -1)] - EPOCH_MS
    packed = np.hstack([rows[:, 6:1530], rows[:, 1542:3072], rows[:, 3084:4530]])
    raw = packed.reshape(-1, 500, 3, 3).astype(np.int32) @ np.array([4096, 64, 1], np.int32)
    raw = np.where(raw >= 1 << 17, (1 << 17) - raw, raw)
    pad = (raw == 37449).all(2)
    if pad[:-1].any():
        raise ValueError(f"Non-terminal padding in {name}")
    good = ~(pad | (raw == 99990).all(2))
    t = (ms[:, None] * 1000 + np.arange(500) * STEP_US)[good]
    xyz = raw[good] / 100
    if np.abs(xyz).max() > 200 or np.diff(t).min() < -1000000:
        raise ValueError(f"Check values or time ordering in {name}")
    breaks = [(ms[i] / 1000) for i in np.flatnonzero(np.diff(kept) > 1) + 1]
    audit = [
        name,
        len(chunks) - len(lost),
        " ".join(map(str, lost)),
        (~complete).sum(),
        pad.sum(),
        (np.diff(t) <= 0).sum(),
        len(t),
        utc(t[0] / 1e6),
        utc(t[-1] / 1e6),
    ]
    order = t.argsort(kind="stable")
    return t[order] / 1e6, xyz[order], breaks, audit


def station_frames():
    with (HERE / "august.csv").open() as fp:
        for source in csv.DictReader(fp):
            start = datetime.fromisoformat(source["begin"]) - timedelta(seconds=2)
            stop = datetime.fromisoformat(source["end"]) + timedelta(seconds=2)
            for t, reason, code, slot, value, receiver in frames(source, start, stop):
                if reason or value > 255 or slot >= 90:
                    continue
                yield t, code, slot, value, receiver


def station():
    ticks, receipts = [], []
    for t, code, slot, value, receiver in station_frames():
        s = (t - DAY).total_seconds()
        ticks.append(round(s * 1000))
        if code is not None:
            for _, octal, *_ in commands([(s, code, slot, value, receiver)]):
                receipts.append((s, octal))
    return np.unique(ticks) / 1000, sorted(set(receipts))


def edge(t, xyz, inverse):
    if len(t) != 8 or np.max(abs(np.diff(t) - STEP)) >= 0.02:
        return ["", "", ""]
    delta = xyz[-1] - xyz[0]
    change = delta @ inverse
    j = np.argmax(abs(change))
    if not change[j]:
        return [0, "", ""]
    return [
        round(np.linalg.norm(delta), 4),
        ("+" if change[j] > 0 else "-") + "ABC"[j],
        round(change[j] ** 2 / (change @ change), 5),
    ]


def gaps(t, xyz, breaks, station_times, receipts):
    inverse = np.linalg.inv(np.loadtxt(HERE / "basis.csv", delimiter=",", skiprows=1, usecols=(2, 3, 4)))
    for i in np.flatnonzero(np.diff(t) > 3):
        a, b = t[i : i + 2]
        if a < 0 or b >= SPAN:
            continue
        missing = round((b - a) / STEP) - 1
        left, right = (
            station_times.searchsorted(a + 0.02, side="right"),
            station_times.searchsorted(b - 0.02),
        )
        n = right - left
        side = station_times.searchsorted([a, b])
        bounded = a - station_times[side[0] - 1] <= 5 and station_times[side[1]] - b <= 5
        cmd = " ".join(f"{code}@{utc(s)[11:]}" for s, code in receipts if a - 120 <= s <= b + 120)
        tag = next((kind for ts, kind in breaks if a < ts <= b + 0.001), "")
        before, after = np.linalg.norm(xyz[i : i + 2], axis=1)
        yield [
            utc(a),
            utc(b),
            round(b - a, 6),
            tag,
            missing,
            n,
            int(bounded),
            int(n >= 0.9 * missing / 2),
            round(before, 4),
            round(after, 4),
            round(min(before, after), 4),
            *edge(t[i - 7 : i + 1], xyz[i - 7 : i + 1], inverse),
            *edge(t[i + 1 : i + 9], xyz[i + 1 : i + 9], inverse),
            cmd,
        ]


def replay(check):
    station_times, receipts = station()
    audit, report, days = [], [], []
    previous = None
    for line in (HERE / "magnetic.sha256").read_text().splitlines():
        digest, name = line.split()
        t, xyz, missing, record = decode(name, digest)
        audit.append(record)
        breaks = [(s, "block") for s in missing]
        if previous is not None:
            last, values = previous
            if t[0] <= last[-1]:
                raise ValueError("Check file overlap")
            breaks.append((t[0], "file"))
            t, xyz = np.r_[last, t], np.vstack([values, xyz])
        report.extend(gaps(t, xyz, breaks, station_times, receipts))
        start = 8 if previous is not None else 0
        previous = t[-8:], xyz[-8:]
        for d in np.unique(t[start:] // 86400).astype(int):
            if 0 <= d < 28:
                lo, hi = t.searchsorted([d * 86400, (d + 1) * 86400])
                lo = max(lo, start)
                strength = np.linalg.norm(xyz[lo:hi], axis=1)
                days.append(
                    [d, len(strength), strength.max(), t[lo + strength.argmax()], (strength >= 40).sum()]
                )
    daily = []
    for d in range(28):
        parts = [r for r in days if r[0] == d]
        peak = max(parts, key=lambda r: r[2])
        daily.append(
            [
                utc(d * 86400)[:10],
                sum(r[1] for r in parts),
                round(peak[2], 4),
                utc(peak[3]),
                sum(r[4] for r in parts),
            ]
        )
    save(
        "volumes",
        "file blocks missing_block discarded_records end_padding time_reversals vectors first last",
        audit,
        check,
    )
    save("daily", "utc vectors max_nT peak_utc at_least_40", daily, check)
    save(
        "month",
        "last_valid next_valid separation_s boundary missing good_frames bounded preserved before_nT after_nT weaker_nT change_before axis_before share_before change_after axis_after share_after commands",
        report,
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
