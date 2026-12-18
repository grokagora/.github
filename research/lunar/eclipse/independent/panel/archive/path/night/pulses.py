"""Find the seismic pulse in each sustained SP calibration state transition."""

import argparse
import csv
import hashlib
import itertools
from datetime import datetime, timedelta
from pathlib import Path
from struct import iter_unpack

import numpy as np
from gain import HERE, save, state
from obspy import UTCDateTime, read
from obspy.io.alsep.pse.parser import parse_pse_frame_to_alsep_words
from obspy.io.alsep.wt.parser import parse_wtn_frame_to_alsep_words


def frames(path, start, end, *, include_axes=False):
    wtn = path.name.startswith("wtn.")
    width = 96 if wtn else 72
    raw = path.read_bytes()
    epoch = datetime(start.year - 1, 12, 31)
    lo = round((start - epoch).total_seconds() * 1000)
    hi = round((end - epoch).total_seconds() * 1000)
    for pos in range(0, len(raw), len(raw) if wtn else 19456):
        chunk = memoryview(raw)[32:] if wtn else memoryview(raw)[pos + 16 : pos + 19456]
        for j, (a, b, c) in enumerate(iter_unpack(f">III{width - 12}x", chunk)):
            m = (a << 4) + (b >> 28)
            if not lo <= m < hi or not b & (1 << 17) or c >> 8 != 0xE241D9:
                continue
            if wtn and (b >> 21) & 7 != 2:
                continue
            packet = bytes(chunk[width * j : width * (j + 1)])
            w = (
                parse_wtn_frame_to_alsep_words(packet)
                if wtn
                else parse_pse_frame_to_alsep_words(packet, True)
            )
            samples = [w[k] if k not in (2, 24, 46, 56) else -1 for k in range(2, 65, 2)]
            if include_axes:
                samples.extend(w[k] for k in (9, 25, 41, 57, 11, 27, 43, 59, 13, 29, 45, 61))
            yield epoch + timedelta(milliseconds=m), samples, w[46]


def locate(path, start, end):
    times, samples, commands = zip(*sorted(frames(path, start, end)))
    if len(times) != 90 or not all(
        0.59 <= (v - u).total_seconds() <= 0.62 for u, v in itertools.pairwise(times)
    ):
        raise ValueError(f"Discontinuous bracket at {start}")
    values = np.array(samples).ravel()
    slots = np.flatnonzero(values >= 0)
    baseline = np.median(values[slots])
    # Peak selection is blind to switch direction. Reject isolated large digital steps.
    windows = np.lib.stride_tricks.sliding_window_view(values[slots] - baseline, 5)
    smoothed = np.median(windows, axis=1)
    ix = np.argmax(abs(smoothed))
    frame, slot = divmod(int(slots[ix + 2]), 32)
    return times[frame], samples[frame], slot, smoothed[ix], commands.count((0o65 << 1) | 1)


def match(path, stamp, words, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    candidates = []
    for tr in read(str(path), format="MSEED"):
        idx = round((UTCDateTime(stamp) - tr.stats.starttime) * 53)
        lo = max(0, idx - 60 * 53)
        hi = min(len(tr) - 31, idx + 60 * 53)
        if lo >= hi:
            continue
        windows = np.lib.stride_tricks.sliding_window_view(tr.data[lo : hi + 31], 32)
        for j in np.flatnonzero((windows == words).all(axis=1)):
            candidates.append((tr, int(lo + j)))
    if len(candidates) != 1:
        raise ValueError(f"{stamp}: {len(candidates)} waveform matches")
    tr, index = candidates[0]
    return tr, index, (tr.stats.starttime + index / 53 - UTCDateTime(stamp))


def background(values):
    blocks = values.reshape(-1, 530)
    valid = blocks != -1
    ok = valid[:, 1:] & valid[:, :-1]
    n = ok.sum(1)
    squares = np.sum(np.diff(blocks.astype(float), axis=1) ** 2, axis=1, where=ok)
    keep = (n >= 390) & (squares > 0)
    if keep.sum() < 12:
        return ""
    return f"{np.median(np.sqrt(squares[keep] / n[keep])):.6f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with (args.root / "midnights.csv").open() as fp:
        nights = {r["utc"]: r for r in csv.DictReader(fp)}
    with (HERE / "brackets.csv").open() as fp:
        pairs = list(csv.DictReader(fp))
    rows = []
    for row in pairs:
        date, start, end = [datetime.fromisoformat(row[k]) for k in ("utc", "last_utc", "next_utc")]
        if row["last_tape"] != row["next_tape"]:
            raise ValueError("Bracket spans two tapes")
        name = row["last_tape"]
        cache = args.cache or (
            args.root / ".raw" if name.startswith("wtn") else args.root.resolve().parents[3] / ".raw"
        )
        stamp, samples, slot, peak, commands = locate(cache / name, start, end)
        record = nights[row["utc"]]
        tr, index, offset = match(
            args.root / ".raw" / f"{date:%Y-%j}.mseed", stamp, samples, record["sha256"]
        )
        on = state(int(row["next_code"])) % 2 == 0
        marker = stamp + timedelta(seconds=slot / 53)
        # Four minutes on either side with a one-minute buffer around the pulse.
        i = index + slot
        before = background(tr.data[i - 300 * 53 : i - 60 * 53]) if i >= 300 * 53 else ""
        after = background(tr.data[i + 60 * 53 : i + 300 * 53]) if i + 300 * 53 <= len(tr) else ""
        rows.append(
            [
                row["utc"],
                marker.isoformat(timespec="milliseconds"),
                slot,
                "on" if on else "off",
                commands,
                peak,
                f"{offset:.6f}",
                before,
                after,
                record["median_rms"],
            ]
        )
    save(
        "pulses.csv",
        "utc peak_estimate_utc slot0 sp_after cmd065 signed_median5 xa_offset_s before_rms after_rms night_rms",
        rows,
        args.check,
    )
    ratios = [
        float(row[8]) / float(row[7]) if row[3] == "on" else float(row[7]) / float(row[8])
        for row in rows
        if row[7] and row[8]
    ]
    print(
        len(rows), "brackets", sum((row[3] == "on") == (row[5] > 0) for row in rows), "matching polarity"
    )
    print(len(ratios), "with nearby background, median on/off", round(float(np.median(ratios)), 4))


if __name__ == "__main__":
    main()
