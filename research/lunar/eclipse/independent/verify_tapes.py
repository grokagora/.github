"""Reconstruct the archived tables directly from cached PSE tapes as 16-bit integers."""

import csv
import gzip
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from struct import Struct

HERE = Path(__file__).parent
SOLAR = {26: "AX5", 41: "AX6", 84: "AX4"}
SHIELD = {27: "AT1", 35: "AE8", 42: "AT2"}
HALF = timedelta(hours=6)
# A 19 KiB record is eight header halfwords followed by 3 or 6 blocks of 90 frames.
RECORD = Struct(">9728H")


def frames(data, station, year, channels):
    for record in RECORD.iter_unpack(data):
        if record[:2] != (1, station) or record[4] != year or record[5] not in (0, 1):
            raise ValueError(f"Bad tape header at station {station} in {year}")
        width, hk = (18, 10) if record[5] else (36, 20)
        for i in range(8, len(record), width):
            channel = (record[i + 5] & 255) // 2
            if channel not in channels or record[7] >> ((i - 8) // (90 * width)) & 1:
                continue
            if record[i + 4] != 0xE241 or record[i + 5] >> 8 != 0xD9:
                continue
            high, mid, low = record[i:i + 3]
            # The clock flag only exists from 1973. Reject flagged times and bad samples.
            if high >= 32768 or low & 254 != 2 or record[i + hk] >= 16384:
                continue
            ms = high * 1048576 + mid * 16 + low // 4096
            yield ms, channel, record[i + hk] // 64


def verify(name, moons):
    expected = {}
    with (HERE / f"{name}-tapes.csv").open() as fp:
        sources = list(csv.DictReader(fp))
    for src in sources:
        site = int(src["site"])
        start, end = (datetime.fromisoformat(src[k]) for k in ("begin", "end"))
        center, = (m for m in moons if start < m + HALF and end >= m - HALF)
        origin = datetime(start.year, 1, 1) - timedelta(days=1)
        tape = Path(src["file"]).name
        data = (HERE / ".raw" / tape).read_bytes()
        if hashlib.md5(data).hexdigest() != src["md5"]:
            raise ValueError(f"Source digest differs for {tape}")
        channels = SOLAR if name == "optical" else SHIELD if site == 16 else SHIELD | SOLAR
        for ms, frame, value in frames(data, site, start.year, channels):
            t = origin + timedelta(milliseconds=ms)
            if center - HALF <= t < center + HALF:
                key = (str(center.date()), str(site), t.isoformat(timespec="milliseconds"), channels[frame])
                expected.setdefault(key, (str(value), str(frame), tape))

    with gzip.open(HERE / f"{name}-raw.csv.gz", "rt") as fp:
        reader = csv.reader(fp)
        if next(reader) != ["date", "site", "utc", "channel", "count", "frame", "tape"]:
            raise ValueError("Unexpected columns")
        for (key, row), actual in zip(sorted(expected.items()), reader, strict=True):
            if tuple(actual) != key + row:
                raise ValueError(f"Mismatch in {name} at {key}")
    print(f"{name} verified {len(expected)} readings from {len(sources)} tapes")


if __name__ == "__main__":
    with (HERE.parent / "moons.csv").open() as fp:
        moons = [datetime.fromisoformat(r["full_moon_ut"]) for r in csv.DictReader(fp)]
    for name in ("shield", "optical"):
        verify(name, moons)
