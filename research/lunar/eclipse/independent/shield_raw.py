"""Decode central-station housekeeping from JAXA PSE tapes.

The source list records the daily files in the Exabyte inventory, using
the nominal tape dates in Technical Report 118 to exclude stray timestamps
on unrelated files. The archive time is ground reception at frame start.
No light-time, within-frame or fitted timing correction is applied.
"""

import argparse
import csv
import gzip
import hashlib
import io
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path
from struct import Struct

HERE = Path(__file__).parent
CACHE = HERE / ".raw"
URL = "https://data.darts.isas.jaxa.jp/pub/apollo/pse/"
HEADER = Struct(">8H")
# First two time words, packed sync/frame count, then the word containing
# housekeeping. The later Apollo 12 format drops the short-period samples.
FORMATS = {0: Struct(">III28xI28x"), 1: Struct(">III8xI12x")}
COMMON = {27: "AT1", 42: "AT2", 35: "AE8"}
SOLAR = {84: "AX4", 26: "AX5", 41: "AX6"}
TARGETS = ("1972-07-26", "1974-06-04", "1974-11-29", "1975-05-25", "1975-11-18")


def windows():
    with (HERE.parent / "moons.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    previous = None
    for row in rows:
        center = datetime.fromisoformat(row["full_moon_ut"])
        if center < datetime(1972, 4, 22):
            continue
        if not row["kind"]:
            previous = center
        if center.date().isoformat() in TARGETS:
            if previous is None:
                raise ValueError(f"No control for {center}")
            yield previous
            yield center


def fetch(row):
    CACHE.mkdir(exist_ok=True)
    path = CACHE / Path(row["file"]).name
    src = path if path.exists() else path.with_suffix(path.suffix + ".part")
    if src != path:
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "180",
                        "-o", src, URL + row["file"]], check=True)
    with src.open("rb") as fp:
        if hashlib.file_digest(fp, "md5").hexdigest() != row["md5"]:
            raise ValueError(f"{path.name} differs from the Exabyte index")
    if src != path:
        src.replace(path)
    return path


def decode(path, site, year, start, end, channels, rejected):
    # The first day on these tapes is day one. Zero-filled unused frames lack sync.
    origin = datetime(year, 1, 1) - timedelta(days=1)
    with path.open("rb") as fp:
        while record := fp.read(19456):
            if len(record) != 19456:
                raise ValueError(f"Truncated record in {path.name}")
            kind, station, _, _, yr, fmt, _, flags = HEADER.unpack_from(record)
            if (kind, station, yr) != (1, site, year) or fmt not in FORMATS:
                raise ValueError(f"Unexpected header in {path.name}")
            if fmt == 1 and site != 12:
                raise ValueError(f"Short frame outside Apollo 12 in {path.name}")
            frames = FORMATS[fmt].iter_unpack(memoryview(record)[16:])
            for i, (high, low, sync, data) in enumerate(frames):
                frame = (sync >> 1) & 127
                if frame not in channels:
                    continue
                ms = ((high & 0x7FFFFFFF) << 4) + (low >> 28)
                t = origin + timedelta(milliseconds=ms)
                if not start <= t < end:
                    continue
                reason = invalid(flags, i, high, low, sync, data)
                if reason:
                    rejected[reason] += 1
                    continue
                yield t, frame, channels[frame], data >> 22


def invalid(flags, i, high, low, sync, data):
    if flags & (1 << (i // 90)):
        return "tape_read"
    if high >> 31:
        return "clock_substitution"
    if (low >> 18) & 63:
        return "bit_error"
    if not (low >> 17) & 1:
        return "slow_rate"
    # Two ten-bit sync words and the two high bits of word 3 surround spare bits.
    if sync >> 8 != 0xE241D9:
        return "sync"
    if data >> 22 > 255:
        return "invalid_hk"


def extract(index, site, center, channels):
    span = timedelta(hours=6)
    start, end = center - span, center + span
    rejected = Counter()
    seen = set()
    readings = []
    for row in index:
        if int(row["site"]) != site:
            continue
        lo, hi = (datetime.fromisoformat(row[k]) for k in ("begin", "end"))
        if lo >= end or hi < start:
            continue
        path = fetch(row)
        for t, frame, name, value in decode(path, site, lo.year, start, end, channels, rejected):
            if (t, frame) in seen:
                rejected["duplicate"] += 1
                continue
            seen.add((t, frame))
            readings.append((t, name, value, frame, path.name))

    times = defaultdict(list)
    for t, name, value, frame, tape in sorted(readings):
        times[name].append(t)
        yield center.date(), site, t.isoformat(timespec="milliseconds"), name, value, frame, tape

    print(center.date(), site, len(readings), "rejected", dict(rejected))
    for name in sorted(channels.values()):
        bounds = [start, *times[name], end]
        longest = max((b - a).total_seconds() for a, b in pairwise(bounds))
        print(name, len(times[name]), "max spacing incl. edges (s)", longest)


def build(manifest, requests):
    with (HERE / manifest).open() as fp:
        index = list(csv.DictReader(fp))
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["date", "site", "utc", "channel", "count", "frame", "tape"])
    for center, site, channels in requests:
        writer.writerows(extract(index, site, center, channels))
    return out.getvalue().encode()


def save(name, data, check):
    output = HERE / name
    if check:
        if gzip.decompress(output.read_bytes()) != data:
            raise ValueError(f"{output.name} differs")
    else:
        output.write_bytes(gzip.compress(data, mtime=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    requests = ((t, s, channels) for t in windows()
                for s, channels in ((14, COMMON | SOLAR), (16, COMMON)))
    save("shield-raw.csv.gz", build("shield-tapes.csv", requests), args.check)
