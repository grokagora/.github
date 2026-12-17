"""Reproduce the Apollo three-station window and time-tag audit."""

import argparse
import csv
import gzip
import hashlib
import io
import struct
import subprocess
from bisect import bisect_left, bisect_right
from datetime import UTC, datetime, timedelta
from itertools import groupby, product
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
SITES = ("14", "15", "16")


class Window(NamedTuple):
    start: datetime
    minutes: int
    row: int
    label: int
    nominal: datetime


def windows(cal, site):
    with gzip.open(cal / f"sp{site}.csv.gz", "rt") as fp:
        for r in csv.DictReader(fp):
            if r["Start"] == "NaT":
                continue
            start, end = [datetime.strptime(r[k], "%d/%m/%Y %H:%M") for k in ("Start", "End")]
            nominal = datetime(int(r["YYYY"]), 1, 1, start.hour, start.minute) + timedelta(
                days=int(r["DOY"]) - 1
            )
            yield Window(
                start, int((end - start).total_seconds() // 60), int(r["ID"]), int(r["Type"]), nominal
            )


def triples(s14, s15, s16):
    indexes = [([w.start for w in rows], rows) for rows in (s15, s16)]
    slack = timedelta(minutes=3)
    for x in s14:
        pair = []
        for tags, rows in indexes:
            i = bisect_left(tags, x.start - slack)
            j = bisect_right(tags, x.start + slack)
            pair.append([y for y in rows[i:j] if y.start.date() == x.start.date()])
        for y, z in product(*pair):
            yield x, y, z


def records(cache):
    cache.mkdir(parents=True, exist_ok=True)
    with (HERE / "inputs.csv").open() as fp:
        for row in csv.DictReader(fp):
            path = cache / row["filename"]
            src = path if path.exists() else path.with_suffix(".part")
            if src != path:
                subprocess.run(
                    ["curl", "-fsSL", "--retry", "3", "--max-time", "90", "-o", str(src), row["source"]],
                    check=True,
                )
            if hashlib.sha256(src.read_bytes()).hexdigest() != row["sha256"]:
                raise ValueError(f"Unexpected bytes in {path.name}")
            if src != path:
                src.replace(path)
            yield path


def coverage(path):
    # This reader handles only the pinned XA miniSEED 2 ATT records.
    tagged = {s: set() for s in SITES}
    with path.open("rb") as fp:
        while block := fp.read(4096):
            if block[15:18] != b"ATT":
                continue
            offset = int.from_bytes(block[44:46], "big")
            fmt = next(i for i in (48, 56) if block[i : i + 2] == b"\x03\xe8")
            if len(block) != 4096 or block[fmt + 4 : fmt + 7] != bytes((5, 1, 12)):
                raise ValueError(f"Expected 4 KiB big-endian float64 ATT record in {path.name}")
            n = int.from_bytes(block[30:32], "big")
            tags = struct.unpack_from(f">{n}d", block, offset)
            tagged[block[9:11].decode()].update(int(t) for t in tags if t > 0)
    if not all(tagged.values()):
        raise ValueError(f"Missing station in {path.name}")
    return tagged


def gaps(triple, path):
    x = triple[0]
    if x.start.strftime("%Y%m%d%H%M") != path.stem:
        raise ValueError(f"Manifest mismatch at {path.name}")
    start = max(w.start for w in triple).replace(tzinfo=UTC)
    end = min(w.start + timedelta(minutes=w.minutes) for w in triple).replace(tzinfo=UTC)
    interval = set(range(int(start.timestamp()), int(end.timestamp())))
    missing = [interval - tags for tags in coverage(path).values()]
    together = set.intersection(*missing)
    runs = (
        [t for _, t in group]
        for _, group in groupby(enumerate(sorted(together)), key=lambda p: p[1] - p[0])
    )
    longest = max(runs, key=len, default=[])
    first = datetime.fromtimestamp(longest[0], UTC).strftime("%H:%M:%S") if longest else ""
    return [x.start.isoformat(), len(interval), *map(len, missing), len(together), len(longest), first]


def save(name, header, rows, check):
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(header)
    out.writerows(rows)
    path = HERE / name
    data = buf.getvalue().encode()
    if not check:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"{name} differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calendar", type=Path, default=HERE.parent)
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    a, b, c = (sorted(windows(args.calendar, s)) for s in SITES)
    matches = list(triples(a, b, c))
    alt = sorted(w._replace(start=w.nominal) for w in b)
    print("Start", len(matches), "alternative S15 YYYY/DOY", len(list(triples(a, alt, c))))
    print(
        "S14 or S16 type 0",
        sum(0 in (x.label, z.label) for x, y, z in matches),
        "both",
        sum(x.label == z.label == 0 for x, y, z in matches),
    )
    with (args.calendar / "crosswalk.csv").open() as fp:
        walk = {int(r["start_row"]): r["proposed_type"] for r in csv.DictReader(fp)}
    print(
        "S15 proposed type 0",
        sum(walk[y.row] == "0" for _, y, _ in matches),
        "unresolved",
        sum(not walk[y.row] for _, y, _ in matches),
    )
    header = [f"{k}{s}" for s in SITES for k in ("utc", "duration_min", "id", "type")]
    rows = []
    for group in matches:
        y = group[1]
        rows.append(
            [v for w in group for v in (w.start.isoformat(), w.minutes, w.row, w.label)]
            + [y.nominal.date(), walk[y.row]]
        )
    save("triples.csv", header + ["doy_date15", "proposed_type15"], rows, args.check)
    data = [gaps(triple, path) for triple, path in zip(matches, records(args.cache), strict=True)]
    save(
        "gaps.csv",
        [
            "start14",
            "intersection_s",
            "miss14",
            "miss15",
            "miss16",
            "common_s",
            "longest_s",
            "longest_start",
        ],
        data,
        args.check,
    )
    for k in (5, 10, 30, 60, 180):
        print(f"At least {k} consecutive seconds missing from all three", sum(row[-2] >= k for row in data))


if __name__ == "__main__":
    main()
