"""Measure station clock coverage in the matched intervals using NASA PDS ATT."""

import argparse
import csv
import hashlib
import itertools
import struct
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PDS = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/continuous_waveform"
FIELDS = ("eclipse_date", "station", "offset", "seconds_p", "att_p", "seconds_u", "att_u",
          "seconds_total", "att_total")
# The station clock is sampled approximately every 0.604 s.
INTERVAL = 0.604


def decode(raw):
    # These PDS ATT files use 4096-byte MiniSEED 2 records of big-endian doubles.
    if not raw or len(raw) % 4096:
        raise ValueError("Incomplete ATT file")
    for start in range(0, len(raw), 4096):
        block = raw[start:start+4096]
        count, = struct.unpack_from(">H", block, 30)
        offset, index = struct.unpack_from(">HH", block, 44)
        for _ in range(block[39]):
            code, next_index = struct.unpack_from(">HH", block, index)
            if code == 1000:
                break
            index = next_index
        else:
            raise ValueError("Missing ATT format")
        if block[15:18] != b"ATT" or block[index+4:index+7] != bytes((5, 1, 12)):
            raise ValueError("Unexpected MiniSEED channel or encoding")
        for value in struct.unpack_from(f">{count}d", block, offset):
            if value != -1:
                yield value


def load(station, day, cache):
    name = f"xa.s{station}..att.{day:%Y.%j}.0.mseed"
    url = f"{PDS}/s{station}/{day:%Y/%j}/{name}"
    if cache:
        raw = (cache / name).read_bytes()
    else:
        raw = subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--max-time", "90", url])
    return url, hashlib.sha256(raw).hexdigest(), list(decode(raw))


def coverage(clock, a, b):
    lo = a.replace(tzinfo=timezone.utc).timestamp()
    hi = b.replace(tzinfo=timezone.utc).timestamp()
    points = sorted(x for x in clock if lo <= x < hi)
    seconds = sum(min(y-x, INTERVAL) for x, y in itertools.pairwise(points))
    return int(hi-lo), f"{seconds:.3f}"


def calculate(cache):
    with (HERE / "matches.csv").open() as f:
        for row in csv.DictReader(f):
            times = [datetime.fromisoformat(row[k]) for k in ("p1", "u1", "u2", "u3", "u4", "p4")]
            days = sorted({times[0].date(), times[-1].date()})
            entries = [load(row["station"], day, cache) for day in days]
            clock = [x for _, _, samples in entries for x in samples]
            values = [row[k] for k in FIELDS[:3]]
            for a, b in zip(times[:3], times[5:2:-1]):
                values.extend(coverage(clock, a, b))
            yield values, [(url, digest) for url, digest, _ in entries]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="directory of existing NASA ATT files")
    args = parser.parse_args()
    rows, sources = zip(*calculate(args.cache))
    with (HERE / "coverage.csv").open("w") as f:
        csv.writer(f, lineterminator="\n").writerows((FIELDS, *rows))
    with (HERE / "sources.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("url", "sha256"))
        writer.writerows(itertools.chain.from_iterable(sources))
