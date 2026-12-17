"""Rank every day using only compressed lengths in the Caltech v2 ZIP directory."""

import argparse
import csv
import hashlib
import io
import re
import struct
import subprocess
import zipfile
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
URL = "https://data.caltech.edu/api/records/d7mk4-f8t44/files/LSPE_sac_hourly.zip/content"
TAIL = "193deb8e4ea5565c0c685e0d9079625a513c3d76db76a071b40114b739bff160"
MEMBER = re.compile(r"LSPE_sac_hourly_metacorr/(\d{8})/\1_17Geo([1-4])_(\d\d)_ID")


def load(path):
    if path:
        raw = path.read_bytes()
    else:
        raw = subprocess.check_output(["curl", "-fsSL", "--retry", "3", "--range",
                                       "-3470445", "--max-filesize", "3470445", URL])
    if hashlib.sha256(raw).hexdigest() != TAIL:
        raise ValueError("Check archive version")
    # Rebase the ZIP64 directory and end locator to the fetched suffix.
    data = bytearray(raw)
    struct.pack_into("<Q", data, len(data) - 34, len(data) - 98)
    struct.pack_into("<Q", data, len(data) - 50, 0)
    lengths = defaultdict(dict)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for entry in archive.infolist():
            found = MEMBER.fullmatch(entry.filename)
            if not found or entry.file_size != 1728512:
                continue
            day, sensor, hour = found.groups()
            t = datetime.strptime(day + hour, "%Y%m%d%H")
            if t in lengths[sensor]:
                raise ValueError(f"Duplicate {t} {sensor}")
            lengths[sensor][t] = entry.compress_size
    return lengths


def ratios(lengths):
    times = set().union(*lengths.values())
    start, stop = min(times), max(times)
    offsets = {i: timedelta(hours=i) for i in range(-6, 6)}
    usable = []
    for key in "1234":
        series = lengths[key]
        threshold = median(series.values()) / 2
        usable.append({t: n for t, n in series.items() if n >= threshold})
        print(key, len(series), threshold*2, len(usable[-1]))
    for i in range((stop - start) // timedelta(hours=1) + 1):
        t = start + timedelta(hours=i)
        by_sensor = []
        for series in usable:
            a, b, c = [[series[t+offsets[k]] for k in span if t+offsets[k] in series]
                       for span in (range(-6, -3), range(-2, 2), range(3, 6))]
            if len(a) >= 2 and len(b) >= 3 and len(c) >= 2:
                by_sensor.append(median(b)/median(a+c))
        yield t, median(by_sensor) if len(by_sensor) >= 3 else None


def analyze(lengths):
    per_day = defaultdict(list)
    hourly = dict(ratios(lengths))
    for t, score in hourly.items():
        per_day[t.date()].append((t, score))
    best = {}
    for d, group in per_day.items():
        valid = [(t, x) for t, x in group if x is not None]
        if valid:
            best[d] = max(valid, key=lambda x: x[1])
    order = sorted(best, key=lambda d: -best[d][1])
    ranks = {d: i for i, d in enumerate(order, 1)}
    rows = [["date", "hours", "peak", "score", "rank"]]
    for d, group in per_day.items():
        t, peak = best.get(d, (None, None))
        rows.append([d, sum(x is not None for _, x in group), t.isoformat() if t else "",
                     f"{peak:.10f}" if peak is not None else "", ranks.get(d, "")])
    print("days", len(ranks))
    with (HERE.parent / "moons.csv").open() as fp:
        for row in csv.DictReader(fp):
            m = datetime.fromisoformat(row["full_moon_ut"])
            if min(hourly) <= m <= max(hourly):
                t = (m + timedelta(minutes=30)).replace(minute=0)
                print(t, hourly[t])
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tail", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows(analyze(load(args.tail)))
    out = HERE / "directory-days.csv"
    if args.check:
        if out.read_text() != buf.getvalue():
            raise ValueError("ZIP ranks changed")
    else:
        out.write_text(buf.getvalue())
