"""Decode normal-rate ALSEP work tapes, using reception time at frame start."""

import argparse
import csv
import gzip
import hashlib
import io
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from struct import Struct

HERE = Path(__file__).resolve().parent
URL = "https://data.darts.isas.jaxa.jp/pub/apollo/pse/"
HEADER = Struct(">8H")
FRAME = Struct(">III36xI44x")
SITES = {2: 15, 4: 14}
MODE = {2: "10011", 4: "10110"}
CHANNELS = {83: "AX1", 30: "AX2", 56: "AX3", 84: "AX4", 26: "AX5", 41: "AX6",
            27: "AT1", 42: "AT2", 35: "AE8"}


def load(row, cache):
    path = cache / Path(row["file"]).name
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "240", "-o",
                        path, URL + row["file"]], check=True)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != row["sha256"] or hashlib.md5(data).hexdigest() != row["md5"]:
        raise ValueError(f"{path.name} differs from manifest")
    kind, active, n, tape, year, *_ = HEADER.unpack_from(data)
    packed = "".join(str(active >> i & 7) for i in (12, 9, 6, 3, 0))
    if (kind, packed, n, tape, year) != (3, row["active"], len(packed.replace("0", "")),
                                        int(row["tape_id"]), int(row["begin"][:4])):
        raise ValueError(f"Unexpected header in {path.name}")
    if data[:16] != data[16:32] or (len(data)-32) % FRAME.size:
        raise ValueError(f"Unexpected framing in {path.name}")
    return data


def decode(data, active, start, end):
    bits = defaultdict(Counter)
    last = {}
    for hi, lo, sync, hk in FRAME.iter_unpack(memoryview(data)[32:]):
        p = lo >> 21 & 7
        if p not in active or hi >> 31 or not lo & (1 << 17) or sync >> 8 != 0xE241D9:
            continue
        ms = hi << 4 | lo >> 28
        frame = sync >> 1 & 127
        if 1 <= frame <= 5:
            bits[p, frame][sync & 1] += 1
        # A corrupt frame counter can nominate a different housekeeping channel.
        receiver = lo >> 24 & 15
        prev_ms, prev_frame = last.get((p, receiver), (-1, -1))
        last[p, receiver] = ms, frame
        if not start <= ms < end or frame not in CHANNELS:
            continue
        if prev_frame != frame-1 or not 590 <= ms-prev_ms <= 620:
            continue
        count = hk & 1023
        if count <= 255:
            yield SITES[p], ms, frame, count
    for p in active:
        # The bit rate and instrument ID encoded by ALSEP must agree with the ground label.
        for i, bit in enumerate(MODE[p], 1):
            counts = bits[p, i]
            if counts.total() < 10 or counts[int(bit)] < 0.99 * counts.total():
                raise ValueError(f"Inconsistent package {p} at frame {i}")


def unique(readings):
    # Simultaneous tracking stations and overlapping tapes repeat the same sample.
    # Combine receipts within 1 s. Omit conflicts rather than choose by value.
    for (site, frame), observations in sorted(readings.items()):
        group = []
        for sample in sorted(observations):
            if group and sample[0] - group[0][0] > 1000:
                if len({v for _, v, _ in group}) == 1:
                    ms, count, name = group[0]
                    yield site, ms, frame, count, name
                group = []
            group.append(sample)
        if group and len({v for _, v, _ in group}) == 1:
            ms, count, name = group[0]
            yield site, ms, frame, count, name


def rows(cache):
    with (HERE / "work-tapes.csv").open() as fp:
        groups = defaultdict(list)
        for row in csv.DictReader(fp):
            groups[datetime.fromisoformat(row["full_moon_ut"])].append(row)
    yield ["date", "site", "utc", "channel", "count", "frame", "tape"]
    for moon, sources in sorted(groups.items()):
        epoch = datetime(moon.year, 1, 1)-timedelta(days=1)
        mid = int((moon-epoch).total_seconds())*1000
        readings = defaultdict(list)
        for src in sources:
            tape = Path(src["file"]).name
            active = set(SITES).intersection(map(int, src["active"]))
            data = load(src, cache)
            for site, ms, frame, count in decode(data, active, mid-21600000, mid+21600000):
                readings[site, frame].append((ms, count, tape))
        for site, ms, frame, count, tape in sorted(unique(readings)):
            t = epoch + timedelta(milliseconds=ms)
            yield moon.date(), site, t.isoformat(timespec="milliseconds"), CHANNELS[frame], count, frame, tape


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(rows(args.cache))
    result = buf.getvalue().encode()
    output = HERE / "work.csv.gz"
    if args.check:
        if result != gzip.decompress(output.read_bytes()):
            raise ValueError("Work tape extract changed")
    else:
        output.write_bytes(gzip.compress(result, mtime=0))
    print(len(result.splitlines())-1, "readings")
