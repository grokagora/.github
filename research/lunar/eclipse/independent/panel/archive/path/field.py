"""Decode the Apollo 15 magnetometer during the August 1, 1971 station 8 visit."""

import argparse
import csv
import hashlib
import io
import math
import statistics
import subprocess
import tarfile
from bisect import bisect_left
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://spdf.gsfc.nasa.gov/pub/data/apollo/apollo15_alsep/lunar_surface_magnetometer_lsm/"
VECTORS = (
    "0.3-sec_magnetic_vectors",
    "PSFP-00162_DD015780_31-JUL-71.tar",
    "cee647feeb1972a9a44b5419cebc7230cc8718fd705cd8d0fbfbb3631b52185d",
)
FILTERED = (
    "sample_decimated_data",
    "PSFP-00207_DD016170_31-JUL-71.tar",
    "20ef3130f58c46cf1d03291f6956eac88c40ad9d6017e0a93b77a24c0eed2656",
)
DAY = datetime(1971, 8, 1)
EPOCH_MS = 213 * 86400000
STEP_US = 301870
WINDOWS = [
    ("day", 0, 86400),
    ("station8", 60915, 65108),
    ("approach", 61711, 61843),
    ("first", 61813, 61873),
    ("second", 62880, 62940),
    ("pre_command", 61711, 61773.831),
]


def blocks(cache, source, *, filename=None):
    directory, name, digest = source
    path = cache / (filename or directory + ".tar")
    if not path.exists():
        cache.mkdir(exist_ok=True, parents=True)
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-time",
                "90",
                "-o",
                str(path),
                BASE + directory + "/" + name,
            ],
            check=True,
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected bytes in {path.name}")
    with tarfile.open(path) as archive:
        (member,) = [x for x in archive if x.isfile()]
        fp = archive.extractfile(member)
        while header := fp.read(2):
            n = int.from_bytes(header, "big")
            data = fp.read(n)
            if len(data) != n:
                raise ValueError("Truncated block")
            yield data


def six(data):
    n = 0
    for byte in data:
        n = (n << 6) | byte
    return n


def component(raw):
    x = six(raw)
    return ((1 << 17) - x if x >= 1 << 17 else x) / 100


def vectors(cache, *, day_offset=0):
    # The first block starts inside a record. The first complete time word follows
    # 1,842 payload bytes. Two 12-byte control fields split its 500 vectors.
    chunks = []
    for i, block in enumerate(blocks(cache, VECTORS), 2):
        if six(block[2:6]) != i or len(block) not in (2760, 300):
            raise ValueError(f"Bad physical block {i}")
        chunks.append(block[12:])
    data = b"".join(chunks)
    previous = -1
    for start in range(1842, len(data) - 4541, 4542):
        row = data[start : start + 4542]
        stamp = six(row[:6]) - EPOCH_MS - day_offset * 86400000
        if not -151000 < stamp < 86400000:
            continue
        if row[1536:1542] != bytes((0, 3, 63, 0, 0, 0)) or row[3078:3084] != bytes((0, 3, 49, 0, 0, 3)):
            raise ValueError(f"Bad control fields at {stamp}")
        packed = row[6:1530] + row[1542:3072] + row[3084:4530]
        for j in range(500):
            t = stamp * 1000 + j * STEP_US
            if not 0 <= t < 86400000000:
                continue
            xyz = tuple(component(packed[k : k + 3]) for k in range(9 * j, 9 * j + 9, 3))
            if xyz == (999.9,) * 3:
                # The last record before the end of one tape segment has padding
                # that overlaps valid times in the next segment.
                yield t / 1e6, None
                continue
            if t <= previous or max(map(abs, xyz)) > 200:
                raise ValueError(f"Check vector at {t}")
            previous = t
            yield t / 1e6, xyz


def decimated(cache):
    records = iter(blocks(cache, FILTERED))
    header = next(records)
    if header[:6] != b"  2 15":
        raise ValueError("Unexpected decimation header")
    for record in records:
        # Spaces represent zero inside the fixed-width millisecond field.
        t = (int(record[:12].replace(b" ", b"0")) - EPOCH_MS) / 1000
        if t >= 65200:
            break
        pair = [next(records), next(records)]
        if t < 60000:
            continue
        for j in range(100):
            i = (j % 50) * 32
            s = pair[j // 50]
            yield t + j * STEP_US * 20 / 1e6, tuple(float(s[k : k + 8]) for k in range(i, i + 24, 8))


def utc(t):
    return (DAY + timedelta(seconds=t)).isoformat(timespec="milliseconds")


def summary(data):
    for name, start, end in WINDOWS:
        sample = [(t, x) for t, x in data if start <= t < end and x is not None]
        t, x = max(sample, key=lambda s: math.hypot(*s[1]))
        levels = [math.hypot(*v) for _, v in sample]
        ys = [v[1] for _, v in sample]
        yield [
            name,
            utc(start),
            utc(end),
            len(levels),
            utc(t),
            *x,
            round(max(levels), 4),
            round(statistics.median(levels), 4),
            min(ys),
            max(ys),
            sum(z > 25 for z in levels),
        ]


def compare(data, filtered):
    # The filtered product can contain values inside flagged source gaps.
    valid = [(t, x) for t, x in data if x and 60500 < t < 65500]
    times = [t for t, x in valid]
    pairs = []
    for t, x in filtered:
        if not 60915 <= t < 65108:
            continue
        i = bisect_left(times, t)
        s, y = min(valid[i - 1 : i + 1], key=lambda v: abs(v[0] - t))
        if abs(s - t) <= 0.2:
            pairs.append((x, y))
    for i, axis in enumerate("XYZ"):
        r = statistics.correlation([x[i] for x, y in pairs], [y[i] for x, y in pairs])
        yield [axis, len(pairs), round(r, 5)]


def save(name, header, rows, check):
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(header.split())
    out.writerows(rows)
    file = HERE / name
    if check:
        if file.read_bytes() != buf.getvalue().encode():
            raise ValueError(f"{name} differs")
    else:
        file.write_bytes(buf.getvalue().encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = list(vectors(args.cache))
    save(
        "windows.csv",
        "window start end valid peak_utc x y z peak_nt median_nt min_y max_y over25",
        summary(data),
        args.check,
    )
    save(
        "extremes.csv",
        "utc x_nt y_nt z_nt magnitude_nt",
        ([utc(t), *x, round(math.hypot(*x), 4)] for t, x in data if x and math.hypot(*x) > 25),
        args.check,
    )
    filtered = list(decimated(args.cache))
    save("agreement.csv", "axis pairs correlation", compare(data, filtered), args.check)
    for name, rows in [("magnetic.csv", data), ("decimated.csv", filtered)]:
        save(
            name,
            "utc x_nt y_nt z_nt",
            ([utc(t), *(x or ("", "", ""))] for t, x in rows if 61620 <= t < 61980 or 62820 <= t < 63000),
            args.check,
        )


if __name__ == "__main__":
    main()
