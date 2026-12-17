"""Compare Explorer 35 Ames and Apollo 15 during the August 1, 1971 approach."""

import argparse
import csv
import hashlib
import io
import itertools
import math
import re
import statistics
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://spdf.gsfc.nasa.gov/pub/data/explorer/explorer35/ames_magnetic_field/5pt12_sec_vectors/"
NAME = "dr001035_f00005.phys"
SHA = "43fd84ca014ca63c7e3ce0949db6cce5ef616f57654658ec9f4321cdbebf4ea2"
COMMAND = datetime.fromisoformat("1971-08-01T17:09:33.831")


def tape(cache):
    cache.mkdir(parents=True, exist_ok=True)
    file = cache / NAME
    if not file.exists():
        subprocess.run(["curl", "-fsSL", "--retry", "3", BASE + NAME, "-o", str(file)], check=True)
    raw = file.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError(f"Check digest of {NAME}")

    # Little-endian length and 12-byte physical control word precede each block.
    pieces = []
    i = 0
    while i < len(raw):
        n = int.from_bytes(raw[i : i + 2], "little")
        if n != 2760 and i + n + 2 != len(raw):
            raise ValueError(f"Bad physical block at {i}")
        pieces.append(raw[i + 14 : i + n + 2])
        i += n + 2
    return b"".join(pieces)


def sequences(data):
    # The Ames tape counts January 1 as day zero. Each sequence has one UTC tag.
    tags = re.finditer(rb"E(\d{6}) 212 (1[78]) (.{2}) (.{2})", data)
    for a, b in itertools.pairwise(tags):
        number = int(a[1])
        if a[2] != b"17":
            break
        row = data[a.start() : b.start()]
        start, end = [
            datetime(1971, 1, 1, int(m[2]), int(m[3]), int(m[4])) + timedelta(days=212) for m in (a, b)
        ]
        n = int(row[119:125])
        if int(b[1]) != number + 1 or len(row) != 132 + 126 * (n - 1):
            raise ValueError(f"Invalid sequence {number}")
        samples = []
        for j in [20, *range(152, len(row), 126)]:
            slot = int(row[j : j + 3])
            strength = float(row[j + 3 : j + 9])
            xyz = [float(row[k : k + 6]) for k in range(j + 81, j + 99, 6)]
            if abs(math.hypot(*xyz) - strength) > 0.14:
                raise ValueError(f"Inconsistent field magnitude at {number}/{slot}")
            samples.append((slot, strength, *xyz))
        yield number, start, end, samples


def read_station(file):
    with file.open() as f:
        for t, x, y, z in list(csv.reader(f))[1:]:
            yield datetime.fromisoformat(t), (float(x), float(y), float(z)) if x else None


def rolling(station):
    # 17 consecutive 0.30187 s records approximate the nominal 5.12 s averaging.
    for i in range(len(station) - 16):
        span = station[i : i + 17]
        if (span[-1][0] - span[0][0]).total_seconds() > 4.84 or any(x is None for t, x in span):
            continue
        xyz = [statistics.fmean(col) for col in zip(*(x for t, x in span))]
        yield math.hypot(*xyz), span[0][0], span[-1][0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--magnetic", type=Path, default=HERE / "magnetic.csv")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    hour = list(sequences(tape(args.cache)))
    groups = [g for g in hour if 571110 <= g[0] <= 571112]
    if [g[0] for g in groups] != [571110, 571111, 571112]:
        raise ValueError("Incomplete Explorer 35 coverage")
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(
        ["sequence", "start_utc", "next_utc", "position", "b_nt", "gse_x_nt", "gse_y_nt", "gse_z_nt"]
    )
    for number, start, end, samples in groups:
        for sample in samples:
            out.writerow([number, start.isoformat(), end.isoformat(), *sample])
    file = HERE / "orbit.csv"
    if args.check:
        if file.read_bytes() != text.getvalue().encode():
            raise ValueError("orbit.csv differs")
    else:
        file.write_bytes(text.getvalue().encode())
    orbit = [v[1] for *_, samples in groups for v in samples]
    print(
        "Explorer 35 count, minimum, median, maximum (nT)",
        len(orbit),
        min(orbit),
        statistics.median(orbit),
        max(orbit),
    )
    background = [v[1] for *_, samples in hour for v in samples]
    print(
        "17 UTC hour count, median, maximum (nT), at least as large as orbital window peak",
        len(background),
        statistics.median(background),
        max(background),
        sum(v >= max(orbit) for v in background),
    )
    station = [(t, x) for t, x in read_station(args.magnetic) if groups[0][1] <= t < groups[-1][2]]
    surface = [math.hypot(*x) for _, x in station if x]
    print(
        "Apollo 15 count, missing, median, maximum (nT)",
        len(surface),
        len(station) - len(surface),
        statistics.median(surface),
        max(surface),
    )
    for label, limit in [("before command", COMMAND), ("all", groups[-1][2])]:
        peak, t0, t1 = max(w for w in rolling(station) if w[2] < limit)
        print(f"Apollo 15 peak 17-sample vector average {label}: {peak:.2f} nT, {t0} to {t1}")


if __name__ == "__main__":
    main()
