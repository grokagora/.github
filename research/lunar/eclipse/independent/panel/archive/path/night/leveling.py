"""Replay the September 1971 motor commands and the short-period response from the JAXA tapes."""

import argparse
import itertools
import sys
from collections import Counter
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import numpy as np
from clock_io import HERE, rows, save
from clock_reading import hour
from obspy import read
from pulses import frames
from receipts import DIGESTS

sys.path.insert(0, str(HERE.parents[1]))
import commands

TAPES = {
    "pse.a15.1.52": (
        "a844e129271d8a7908005a692c6b10e0",
        "cc317803d4155498fec842bfa1247414feefca931446b83201c2b0ab83436375",
    ),
    "pse.a15.1.53": (
        "0d62bece24d70f095c5309d8d3272030",
        "2bee6664d4b10fe1962ef9555db95a5c096990a830df3f4b24293a6516c3594c",
    ),
}
START = datetime(1971, 9, 21, 16, 30)
END = datetime(1971, 9, 22, 16)
OUTLIER = datetime(1971, 9, 22, 10, 30)
STATE = {53: "direction", 68: "gain", 24: "level_mode", 39: "heater", 54: "calibration"}


def stats(samples):
    x = samples.ravel()
    delta = np.diff(x.astype(float))[(x[:-1] >= 0) & (x[1:] >= 0)]
    a, b = x[:-189], x[189:]
    ok = (a >= 0) & (b >= 0)
    return [
        len(delta),
        round(np.sqrt(np.mean(delta**2)), 6),
        ok.sum(),
        round(np.corrcoef(a[ok], b[ok])[0, 1], 6),
    ]


def bracket(path, stamp, code):
    rows = sorted(
        frames(path, stamp - timedelta(seconds=34), stamp + timedelta(seconds=34), include_axes=True)
    )
    t, data, words = zip(*rows)
    i = t.index(stamp)
    if words[i] != (2 * code + 1):
        raise ValueError(f"Unverified command at {stamp}")
    # Leave four full frames (2.4 s) around each side of the command frame.
    for side, j in [("before", i - 54), ("after", i + 5)]:
        times = t[j : j + 50]
        if len(times) != 50 or any(
            not 0.59 < (b - a).total_seconds() < 0.62 for a, b in itertools.pairwise(times)
        ):
            raise ValueError(f"Discontinuous bracket at {stamp} {side}")
        block = np.array(data[j : j + 50])
        axes = block[:, 32:].reshape(50, 3, 4).transpose(1, 0, 2).reshape(3, -1)
        # A long run at the digital rail would otherwise look like a quiet sensor.
        valid = (axes > 0) & (axes < 1023)
        pairs = valid[:, 1:] & valid[:, :-1]
        changes = np.diff(axes.astype(float), axis=1)
        axis_rms = [
            np.sqrt(np.mean(d[ok] ** 2)) if ok.sum() >= 100 else ""
            for d, ok in zip(changes, pairs, strict=True)
        ]
        yield [
            stamp.isoformat(),
            f"{code:03o}",
            side,
            times[0].isoformat(),
            *stats(block[:, :32]),
            *axis_rms,
            *pairs.sum(axis=1),
        ]


def sites(xa):
    for station in ("S12", "S14", "S15"):
        path = xa if station == "S15" else hour(OUTLIER + timedelta(minutes=30), station)
        (trace,) = read(str(path), format="MSEED")
        if trace.stats.station != station or trace.stats.channel != "SHZ" or len(trace) != 190800:
            raise ValueError(f"Different XA recording at {station}")
        present = np.count_nonzero(trace.data >= 0)
        values = stats(trace.data) if present else [0, "", 0, ""]
        yield [station, present, *values, sha256(path.read_bytes()).hexdigest()]


def match_hour(path, xa):
    digest = "1a016b5868a1aba671b30c1d90cb876eec75a8317c21c804adcb690fc21d53f6"
    if sha256(xa.read_bytes()).hexdigest() != digest:
        raise ValueError(xa.name)
    (tr,) = read(str(xa), format="MSEED")
    start = OUTLIER - timedelta(seconds=1)
    end = OUTLIER + timedelta(seconds=3601)
    times, data, _ = zip(*sorted(frames(path, start, end)))
    slots = np.array(data).ravel()
    length = len(tr.data)
    offsets = [
        i for i in range(len(slots) - length + 1) if np.array_equal(slots[i : i + length], tr.data)
    ]
    if len(offsets) != 1:
        raise ValueError(f"{len(offsets)} exact matches to {xa.name}")
    print("XA match", times[0], offsets[0], length, np.count_nonzero(tr.data != -1))
    print("XA pairs, RMS, lag pairs, r189", *stats(tr.data))
    print("r189 by ten minutes", *[stats(chunk)[3] for chunk in np.split(tr.data, 6)])


def replay(cache, xa):
    commands.pse.CACHE = cache
    states = {name: Counter() for name in STATE.values()}
    receipts = []
    status = []
    table = HERE / ".raw" / "cvtfp_15.csv"
    if sha256(table.read_bytes()).hexdigest() != DIGESTS[table.name]:
        raise ValueError(table.name)
    recorded = {
        r["date"].removesuffix("Z"): int(r["command"])
        for r in rows(table)
        if r["MAP"] == "1" and r["date_error"] == r["data_error"] == "-"
    }
    for name, (md5, digest) in TAPES.items():
        src = {"site": "15", "file": f"p15s/{name}", "md5": md5}
        path = commands.pse.fetch(src)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if name == "pse.a15.1.53":
            match_hour(path, xa)
        for t, reason, code, frame, value, _ in commands.frames(src, START, END + timedelta(hours=2)):
            if reason:
                continue
            if OUTLIER <= t < OUTLIER + timedelta(hours=1) and frame in STATE:
                states[STATE[frame]][value] += 1
            if frame in (39, 54):
                status.append([t.isoformat(), STATE[frame], value])
            if t >= END and code != 0o72:
                continue
            if code in (0o70, 0o71, 0o72, 0o76):
                if recorded.get(t.isoformat(timespec="microseconds")) != code - 0o62:
                    raise ValueError(f"Different command in supplement at {t}")
                receipts.append((t, code, path))
    save("leveling_status.csv", "frame_utc channel code", status)
    for k, counts in states.items():
        print(k, sorted(counts.items()))
    first_heater = min(t for t, code, _ in receipts if code == 0o76)
    for t, code, path in sorted(receipts):
        print(t, f"{code:03o}")
        if code != 0o76 or t == first_heater:
            yield from bracket(path, t, code)


def windows(times, samples, codes):
    events = [i for i, word in enumerate(codes) if word == ((0o72 << 1) | 1)]
    delay = events[1] - events[0]
    gaps = np.r_[
        0, np.cumsum([not 0.59 < (v - u).total_seconds() < 0.62 for u, v in itertools.pairwise(times)])
    ]
    x = np.array(samples, dtype=float)
    valid = (x[:, 1:] >= 0) & (x[:, :-1] >= 0)
    if not np.all(valid.sum(axis=1) == 24):
        raise ValueError("Unexpected short-period sample layout")
    squares = np.sum(np.diff(x, axis=1) ** 2, where=valid, axis=1)
    total = np.r_[0, np.cumsum(squares)]
    for width in (25, 40, 50, 60, 75, 90):
        for guard in (2, 4, 8):
            span = width + guard
            j = np.arange(span, len(times) - delay - span)
            j = j[gaps[j - span] == gaps[j + delay + span]]
            first = np.array([j - span, j + guard + 1, j + delay - span, j + delay + guard + 1])
            rms = np.sqrt((total[first + width] - total[first]) / (24 * width))
            ratio = np.minimum(rms[0], rms[3]) / np.maximum(rms[1], rms[2])
            (i,) = np.flatnonzero(j == events[0])
            peak = np.argmax(ratio)
            distant = np.abs(j - events[0]) > delay + 2 * span
            yield [
                width,
                guard,
                delay,
                len(j),
                round(ratio[i], 6),
                np.sum(ratio >= ratio[i]),
                round(ratio[peak], 6),
                times[j[peak]].isoformat(),
                j[peak] - events[0],
                round(np.max(ratio[distant]), 6),
            ]


def lag(x, n):
    a, b = x[:-n], x[n:]
    valid = (a >= 0) & (b >= 0)
    return np.corrcoef(a[valid], b[valid])[0, 1]


def tempo(records):
    for date in (
        datetime(1971, 9, 21, 21, 30),
        datetime(1971, 9, 22),
        OUTLIER,
        OUTLIER + timedelta(minutes=30),
    ):
        end = date + timedelta(minutes=10)
        time, blocks, _ = zip(*(row for row in records if date <= row[0] < end))
        gaps = sum(not 0.59 < (b - a).total_seconds() < 0.62 for a, b in itertools.pairwise(time))
        if gaps:
            raise ValueError(f"{gaps} timing gaps at {date}")
        x = np.array(blocks, dtype=float).ravel()

        r, slots = max((lag(x, i), i) for i in range(133, 319))
        # A longer baseline reduces the quantization of the period by the sample grid.
        five, span = max((lag(x, i), i) for i in range(5 * slots - 5, 5 * slots + 6))
        yield [
            date.isoformat(),
            len(time),
            slots,
            slots / 53,
            r,
            lag(x, 189),
            span,
            five,
            span / (53 * 5),
        ]


def scan(cache):
    records = sorted(row for name in TAPES for row in frames(cache / name, START, END))
    times, samples, codes = zip(*records)
    save(
        "leveling_tempo.csv",
        "utc frames slots seconds peak r189 five_slots five_peak period",
        tempo(records),
    )
    save(
        "leveling_scan.csv",
        "width guard delay positions observed at_least_as_high peak peak_utc "
        "peak_minus_actual_frames nonoverlap_peak",
        windows(times, samples, codes),
    )
    first, second = [i for i, k in enumerate(codes) if k == ((0o72 << 1) | 1)][:2]

    series = []
    for i in range(0, len(times) - 90, 90):
        if all(0.59 < (v - u).total_seconds() < 0.62 for u, v in itertools.pairwise(times[i : i + 90])):
            series.append(
                [times[i].isoformat(), times[i + 89].isoformat(), *stats(np.array(samples[i : i + 90]))]
            )
    save("leveling_series.csv", "start end adjacent rms lag_pairs r189", series)
    window = []
    for t, block, word in records:
        if times[first] - timedelta(seconds=80) <= t <= times[second] + timedelta(seconds=140):
            x = np.array(block, dtype=float)
            d = np.diff(x)[(x[:-1] >= 0) & (x[1:] >= 0)]
            # 177 is unassignable in the command verification table.
            command = f"{word >> 1:03o}" if word < 255 and word & 1 else ""
            window.append(
                [
                    t.isoformat(),
                    (t - times[first]).total_seconds(),
                    np.sqrt(np.mean(d**2)),
                    command,
                    int(x[x >= 0].min()),
                    int(x.max()),
                ]
            )
    save("leveling_trace.csv", "frame_utc seconds rms octal minimum maximum", window)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cache", type=Path, default=Path(".raw"))
    parser.add_argument("--xa", type=Path, default=Path(".raw/clock/1971-265-11.mseed"))
    args = parser.parse_args()
    records = list(replay(args.cache, args.xa))
    save(
        "leveling.csv",
        "receipt_utc octal side first_frame_utc adjacent rms lag_pairs r189 mh1 mh2 mhz pairs1 pairs2 pairsz",
        records,
    )
    save("leveling_sites.csv", "station present adjacent rms lag_pairs r189 sha256", sites(args.xa))
    scan(args.cache)
