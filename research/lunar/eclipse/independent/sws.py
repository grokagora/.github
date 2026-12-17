"""Reproduce the Apollo 12 Solar Wind Spectrometer cup-temperature search."""

import argparse
import csv
import hashlib
import io
import subprocess
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median

from hfe_raw import DAY, DELAY, MOON, NIGHT, daily, number, utc

HERE = Path(__file__).parent
PDS = "https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a12sws_raw_arcsav"
RETURN = datetime(1975, 5, 25, 6, 51, 10)
FIRST = date(1975, 4, 3)


def save(name, rows, check):
    stream = io.StringIO()
    csv.writer(stream, lineterminator="\n").writerows(rows)
    out = HERE / f"sws-{name}.csv"
    if check:
        if out.read_text() != stream.getvalue():
            raise ValueError(f"{name} changed")
    else:
        out.write_text(stream.getvalue())


def load(cache, check):
    files = [["file", "sha256", "size"]]
    if check:
        with (HERE / "sws-sources.csv").open() as fp:
            hashes = {r["file"]: r["sha256"] for r in csv.DictReader(fp)}
    for doy in range(93, 183):
        name = f"a12_sws_1975{doy:03}_l1_arcsav_w.tab"
        path = cache / name
        if not path.exists():
            data = subprocess.check_output(["curl", "-fsSL", "--retry", "3", f"{PDS}/data/{name}"])
            path.write_bytes(data)
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if check and hashes[name] != digest:
            raise ValueError(f"Different table for {doy}")
        files.append([name, digest, len(raw)])
        yield name, raw
    save("sources", files, check)


def extract(cache, check):
    points = {}
    counts = Counter()
    for name, raw in load(cache, check):
        header, offsets, *rows = raw.splitlines()
        # PDS DW-14 begins at byte 822, with eight 9-byte subfields.
        starts = range(821, 893, 9)
        if any(header[j:j+9].strip() != b"DW-14 f" for j in starts):
            raise ValueError(f"Unknown schema {name}")
        shifts = [timedelta(milliseconds=int(offsets[j+1:j+7])) for j in starts]
        for row in rows:
            if row[22:23] != b"-" or row.startswith(b"9999"):
                counts["bad clock"] += 8
                continue
            t = datetime.strptime(row[:21].decode(), "%Y-%jT%H:%M:%S.%f")
            for j, dt in zip(starts, shifts):
                n = int(row[j+4:j+7])
                if row[j+8:j+9] != b"-" or n == -9:
                    counts["bad or missing channel"] += 1
                    continue
                stamp = t + dt
                if stamp in points and points[stamp] != n:
                    raise ValueError(f"Conflicting samples at {stamp}")
                if not 0 <= n <= 255:
                    raise ValueError(f"Invalid count {n}")
                points[stamp] = n
    print(len(points), "readings", dict(counts))
    return sorted(points.items())


def run(cache, check):
    data = extract(cache, check)
    controls = [[x for t, x in data if t.date() == d] for d in (NIGHT, DAY)]
    night, day = map(median, controls)
    if min(map(len, controls)) < 30 or night == day:
        raise ValueError("Missing or flat control")
    print("night, day", *( (len(c), median(c)) for c in controls))
    series = [(t, (x-day)/(night-day)) for t, x in data]
    window = [(t, x) for t, x in series if abs(t - MOON) <= timedelta(hours=4)]
    values = dict(data)
    save("window", [["utc", "dn", "index"], *[(utc(t), values[t], number(x)) for t, x in window]], check)
    high = max(x for _, x in window)
    tops = [t for t, x in window if x == high]
    mid = tops[0] + (tops[-1] - tops[0]) / 2
    dt = [(t - RETURN).total_seconds() for t, _ in window]
    before = max((x for x in dt if x < 0), default=None)
    after = min((x for x in dt if x > 0), default=None)
    ok = (before is not None and after is not None and before >= -600 and
          after <= 600 and min(dt) < -3600 and max(dt) > 3600)
    error = (mid - RETURN).total_seconds()
    save("timing", [
        ["night", "day", "n", "before_s", "after_s", "first", "last", "midpoint",
         "peak", "error_s", "baseline_s", "hit"],
        [night, day, len(window), before, after, utc(tops[0]), utc(tops[-1]), utc(mid),
         number(high), error, (mid-DELAY).total_seconds(), int(abs(error) <= 600) if ok else ""],
    ], check)
    # Keep half-count ties exact when comparing scores across the day.
    sign = 1 if night > day else -1
    units = [(t, sign * (x-day)) for t, x in data]
    rows = daily([units], start=FIRST)
    save("daily", [["date", "grids", "peak", "score"],
                   *[(d, n, utc(t), number(v / abs(night-day) if v is not None else None)) for d, n, t, v in rows]], check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    run(args.cache, args.check)
