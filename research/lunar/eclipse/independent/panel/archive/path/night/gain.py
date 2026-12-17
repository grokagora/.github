"""Decode Apollo 15 gain and calibrator housekeeping during the 76 SHZ nights."""

import argparse
import csv
import hashlib
import io
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from math import cos, log, pi, sqrt
from pathlib import Path
from statistics import correlation, median
from struct import Struct

HERE = Path(__file__).resolve().parent
LIMITS = [(0, 0o25), (0o37, 0o110), (0o122, 0o172), (0o205, 0o314)]
CHANNELS = {68: "AL4", 54: "AL7"}
WTN = Struct(">III36xI16xI24x")
PSE = Struct(">III28xI12xI12x")


def state(count):
    return next((i for i, (lo, hi) in enumerate(LIMITS) if lo <= count <= hi), -1)


def frames(src, cache, commands, work):
    if src["file"].startswith("wtns/"):
        data = work.load(src, cache)
        for hi, lo, sync, hk, word in WTN.iter_unpack(memoryview(data)[32:]):
            if (lo >> 21) & 7 != 2 or hi >> 31 or not lo & (1 << 17) or sync >> 8 != 0xE241D9:
                continue
            yield hi << 4 | lo >> 28, lo >> 24 & 15, sync, hk & 1023, word >> 22
        return
    path = commands.pse.fetch(src)
    data = path.read_bytes()
    if "sha256" in src and hashlib.sha256(data).hexdigest() != src["sha256"]:
        raise ValueError(path.name)
    for pos in range(0, len(data), 19456):
        kind, site, _, _, year, fmt, _, flags = commands.pse.HEADER.unpack_from(data, pos)
        if (kind, site, year, fmt) != (1, 15, int(src["utc"][:4]), 0):
            raise ValueError(path.name)
        for i, (hi, lo, sync, hk, word) in enumerate(
            PSE.iter_unpack(memoryview(data)[pos + 16 : pos + 19456])
        ):
            if commands.pse.invalid(flags, i, hi, lo, sync, 0):
                continue
            yield hi << 4 | lo >> 28, lo >> 24 & 15, sync, hk >> 22, word >> 22


def collect(sources, cache, center, commands, work):
    origin = datetime(center.year - 1, 12, 31)
    mid = int((center - origin).total_seconds() * 1000)
    readings = defaultdict(list)
    for src in sources:
        file = Path(src["file"]).name
        previous = {}
        modes = {}
        for ms, receiver, sync, count, cmd in frames(src, cache, commands, work):
            if not mid - 10900000 <= ms < mid + 10800000:
                continue
            f = sync >> 1 & 127
            last, num = previous.get(receiver, (-1, -1))
            previous[receiver] = ms, f
            if f == 1:
                modes[receiver] = (ms, str(sync & 1))
            if receiver not in modes:
                continue
            begin, mode = modes[receiver]
            if 2 <= f <= 5 and len(mode) == f - 1 and num == f - 1 and 590 <= ms - last <= 620:
                modes[receiver] = begin, mode + str(sync & 1)
            if ms < mid - 10800000 or mode != work.MODE[2] or abs(ms - begin - (f - 1) * 603.74) > 100:
                continue
            if num != f - 1 or not 590 <= ms - last <= 620:
                continue
            if f in CHANNELS and count <= 255:
                readings[15, f].append((ms, count, file))
            if cmd in (0o65 * 2 + 1, 0o67 * 2 + 1):
                readings[15, 128 + (cmd >> 1)].append((ms, cmd >> 1, file))
    data = defaultdict(list)
    for _, ms, f, v, file in work.unique(readings):
        data[f].append((origin + timedelta(milliseconds=ms), v, file))
    return data


def summary(utc, data):
    status = []
    for channel in (68, 54):
        values = [v for _, v, _ in data[channel]]
        states = Counter(state(v) for v in values)
        status.extend(
            [len(values), median(values) if values else "", *[states[i] for i in (0, 1, 2, 3, -1)]]
        )
    return [utc, *status, len(data[128 + 0o65]), len(data[128 + 0o67])]


def brackets(utc, data):
    valid = [(t, v, name) for t, v, name in data[54] if state(v) >= 0]
    for i in range(5, len(valid) - 4):
        t0, v0, n0 = valid[i - 1]
        t1, v1, n1 = valid[i]
        if state(v0) % 2 == state(v1) % 2 or not 53 < (t1 - t0).total_seconds() < 56:
            continue
        if (
            len({state(v) % 2 for _, v, _ in valid[i - 5 : i]}) != 1
            or len({state(v) % 2 for _, v, _ in valid[i : i + 5]}) != 1
        ):
            continue
        yield [
            utc,
            t0.isoformat(timespec="milliseconds"),
            t1.isoformat(timespec="milliseconds"),
            v0,
            v1,
            n0,
            n1,
        ]


def save(name, header, rows, check):
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(header.split())
    out.writerows(rows)
    file = HERE / name
    if check:
        if file.read_bytes() != text.getvalue().encode():
            raise ValueError(name)
    else:
        file.write_bytes(text.getvalue().encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=HERE)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root.parents[1]))
    import commands
    import work

    if args.cache:
        commands.pse.CACHE = args.cache
    cache = args.cache or root / ".raw"
    sources = defaultdict(list)
    for path in [root / "thermal.csv", HERE / "gain_tapes.csv"]:
        with path.open() as fp:
            for row in csv.DictReader(fp):
                sources[row["utc"]].append(row)
    results = []
    pairs = []
    suspect = []
    controls = []
    with (root / "midnights.csv").open() as fp:
        for row in csv.DictReader(fp):
            stamp = row["utc"]
            data = collect(sources[stamp], cache, datetime.fromisoformat(stamp), commands, work)
            results.append(summary(stamp, data))
            pairs.extend(brackets(stamp, data))
            for i, (t, count, tape) in enumerate(data[68]):
                if state(count) != 0:
                    suspect.append(
                        [
                            t.isoformat(timespec="milliseconds"),
                            tape,
                            count,
                            data[68][i - 1][1] if i else "",
                            data[68][i + 1][1] if i + 1 < len(data[68]) else "",
                        ]
                    )
            sample = results[-1]
            if min(sample[1], sample[8]) < 120:
                raise ValueError(f"Sparse coverage at {stamp}")
            day = (datetime.fromisoformat(stamp) - datetime(1972, 2, 1)).total_seconds() / 86400
            controls.append(
                (
                    cos(2 * pi * day / 365.2422),
                    log(float(row["median_rms"])),
                    (sample[10] + sample[12]) / sample[8],
                )
            )
    print(
        len(results),
        "dates, summed AL4 count / 0 dB / AL7 / 065 / 067",
        *[sum(r[i] for r in results) for i in [1, 3, 8, 15, 16]],
    )
    for segment in [controls[:9], controls[9:42], controls[42:], controls]:
        x, y, z = zip(*segment)
        a, b = correlation(x, z), correlation(y, z)
        partial = (correlation(x, y) - a * b) / sqrt((1 - a * a) * (1 - b * b))
        print(len(x), "nights, raw and partial r", round(correlation(x, y), 4), round(partial, 4))
    for on in (0, 1):
        x, y = zip(*[(a, b) for a, b, z in controls if abs(z - on) < 0.01])
        print(len(x), "nights within 1% of SP status", on, round(correlation(x, y), 4))
    save("gain_exceptions.csv", "utc tape count previous next", suspect, args.check)
    save(
        "gain.csv",
        "utc n4 median4 db0 db10 db20 db30 other4 n7 median7 both_on lp_only sp_only both_off other7 cmd065 cmd067",
        results,
        args.check,
    )
    save(
        "brackets.csv",
        "utc last_utc next_utc last_code next_code last_tape next_tape",
        pairs,
        args.check,
    )


if __name__ == "__main__":
    main()
