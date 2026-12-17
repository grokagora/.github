# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5"]
# ///
"""Compare the Apollo 15 tape segment to the two EarthScope XA stations."""

import argparse
import csv
import hashlib
import io
import struct
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import numpy as np
from obspy import UTCDateTime, read
from obspy.io.alsep.pse.parser import parse_pse_frame_to_alsep_words

HERE = Path(__file__).resolve().parent
PSE = (
    "https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.90",
    "8b6f9a571cfe4f0aa1c8fb9aca84e0a3f8a94cb3313ae82f05d38c9da51fade0",
)
XA = (
    (
        "https://service.iris.edu/fdsnws/dataselect/1/query?net=XA&sta=S14,S15&cha=ATT,SHZ,MH1,MH2,MHZ"
        "&starttime=1971-10-29T15:50:00&endtime=1971-10-29T16:25:00&format=miniseed"
    ),
    "96b9017720a30f2c9468640aef71d9a31d8aa01071c729fa80533147b737ec9b",
)
WORDS = {
    "MH1": (9, 25, 41, 57),
    "MH2": (11, 27, 43, 59),
    "MHZ": (13, 29, 45, 61),
    "SHZ": tuple(i for i in range(4, 65, 2) if i != 56),
}
ORIGIN = datetime(1970, 12, 31, tzinfo=UTC)


def fetch(path, source):
    url, digest = source
    path.parent.mkdir(parents=True, exist_ok=True)
    src = path if path.exists() else path.with_suffix(".part")
    if src != path:
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "--max-time", "120", "-o", str(src), url], check=True
        )
    if hashlib.sha256(src.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name} differs")
    if src != path:
        src.replace(path)
    return path


def tape(path):
    # Records numbered from 1, frame indices within a record from 0.
    with path.open("rb") as fp:
        for record, lo, hi in [(469, 180, 270), (470, 0, 36)]:
            fp.seek((record - 1) * 19456)
            block = fp.read(19456)
            kind, site, _, number, year, fmt, _, flags = struct.unpack_from(">8H", block)
            if (kind, site, number, year, fmt, flags) != (1, 15, record, 1971, 0, 0):
                raise ValueError("Unexpected record header")
            for i in range(lo, hi):
                start = 16 + 72 * i
                raw = block[start : start + 72]
                high, low, sync = struct.unpack_from(">III", raw)
                if high >> 31 or (low >> 18) & 63 or not (low >> 17) & 1 or sync >> 8 != 0xE241D9:
                    raise ValueError("Bad time, bit error, low rate or missing sync")
                t = ORIGIN + timedelta(milliseconds=(high << 4) + (low >> 28))
                yield (
                    t,
                    record,
                    i,
                    low >> 24 & 15,
                    (sync >> 1) & 127,
                    sync & 1,
                    parse_pse_frame_to_alsep_words(raw, True),
                )


def compare(stream, frames):
    t = np.array([r[0].timestamp() for r in frames])
    s14 = stream.select(station="S14")
    (att,) = s14.select(channel="ATT")
    idx = np.argmin(abs(att.data[:, None] - t), axis=0)
    ms = np.rint((att.data[idx] - t) * 1000).astype(int)
    if np.max(abs(ms)) > 5 or np.any(np.diff(idx) != 1):
        raise ValueError("No consecutive time match")
    s15 = stream.select(station="S15")
    (tags,) = s15.select(channel="ATT")
    before = tags.data[(tags.data > 0) & (tags.data < t[0])].max()
    after = tags.data[tags.data > t[-1]].min()
    print("S15 surrounding ATT", UTCDateTime(before), UTCDateTime(after))
    for tr in s15:
        clip = tr.slice(UTCDateTime(t[0]), UTCDateTime(t[-1]))
        if not len(clip) or np.any(clip.data >= 0):
            raise ValueError(f"Expected missing S15 {tr.id}")
    output = []
    for j, (when, record, i, receiver, frame, bit, words) in enumerate(frames):
        output.append([when.isoformat(timespec="milliseconds"), record, i, receiver, frame, bit, ms[j]])
    for channel, word in WORDS.items():
        (tr,) = s14.select(channel=channel)
        size = 32 if channel == "SHZ" else 4
        # The first short-period slot falls at word 2. LP axes begin at words 9, 11, 13.
        first = (att.stats.starttime - tr.stats.starttime) * tr.stats.sampling_rate
        origin = round(first + (1 if size == 32 else word[0] - 1) * size / 64)
        slot = np.array(word) // 2 - 1 if size == 32 else np.arange(4)
        actual = tr.data[idx[:, None] * size + origin + slot]
        raw = np.array([[r[-1][w] for w in word] for r in frames])
        keep = np.array(word) != 24
        matches = (raw[:, keep] == actual[:, keep]).sum(axis=1)
        print(channel, matches.sum(), "/", len(frames) * keep.sum())
        for j, row in enumerate(output):
            row.append(matches[j])
            if channel == "SHZ":
                mismatch = [str(w) for k, w in enumerate(word) if w != 24 and raw[j, k] != actual[j, k]]
                row.extend(
                    [
                        raw[j, word.index(24)],
                        actual[j, word.index(24)],
                        raw[j, word.index(52)],
                        actual[j, word.index(52)],
                        " ".join(mismatch),
                    ]
                )
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=HERE / ".raw", help="Directory containing pse.a15.1.90")
    parser.add_argument("--mseed", type=Path, default=HERE / ".raw/swap.mseed")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    frames = list(tape(fetch(args.raw / "pse.a15.1.90", PSE)))
    rows = compare(read(str(fetch(args.mseed, XA))), frames)
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(
        [
            "utc",
            "record",
            "index",
            "receiver",
            "frame",
            "mode_bit",
            "s14_minus_pse_ms",
            "mh1_equal",
            "mh2_equal",
            "mhz_equal",
            "shz_equal_ex24",
            "pse24",
            "s14_24",
            "pse52",
            "s14_52",
            "other_shz_mismatch_words",
        ]
    )
    out.writerows(rows)
    path = HERE / "comparison.csv"
    if args.check:
        if path.read_bytes() != buf.getvalue().encode():
            raise ValueError("comparison.csv differs")
    else:
        path.write_bytes(buf.getvalue().encode())


if __name__ == "__main__":
    main()
