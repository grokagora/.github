"""Measure eight full moons on the Apollo 17 geophones, following lspe-plan.md."""

import argparse
import csv
import gzip
import hashlib
import io
import os
import subprocess
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path

import numpy as np
from obspy import read

HERE = Path(__file__).parent
URL = "https://data.caltech.edu/api/records/d7mk4-f8t44/files/LSPE_sac_hourly.zip/content"
SIZE = 15981002384
DIRECTORY = 15977531939
GEOS = range(1, 5)


def moons():
    with (HERE.parent / "moons.csv").open() as source:
        for row in csv.DictReader(source):
            t = datetime.fromisoformat(row["full_moon_ut"])
            if datetime(1976, 9, 1) <= t < datetime(1977, 5, 1):
                yield t


def hours(t):
    hour = t.replace(minute=0)
    for i in range(-6, 7):
        yield hour + timedelta(hours=i)


def name(t, geo):
    return f"LSPE_sac_hourly_metacorr/{t:%Y%m%d}/{t:%Y%m%d}_17Geo{geo}_{t:%H}_ID"


def ranges(archive):
    wanted = {name(h, g) for t in moons() for h in hours(t) for g in GEOS}
    files = sorted(archive.infolist(), key=lambda f: f.header_offset)
    start = end = None
    for entry, following in pairwise(files):
        if entry.filename not in wanted:
            continue
        wanted.remove(entry.filename)
        if start is not None and entry.header_offset != end:
            yield start, end
            start = None
        if start is None:
            start = entry.header_offset
        end = following.header_offset
    if wanted:
        raise ValueError(f"Missing files: {sorted(wanted)}")
    yield start, end


def fetch(cache, start, end):
    path = cache / f"{start}-{end}.bin"
    if not path.exists():
        part = path.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "4",
                "--retry-all-errors",
                "--max-time",
                "180",
                "--range",
                f"{start}-{end - 1}",
                "--max-filesize",
                str(end - start),
                "-o",
                str(part),
                URL,
            ],
            check=True,
        )
        if part.stat().st_size != end - start:
            raise ValueError(f"Short download at {start}")
        part.replace(path)
    return path


def download(cache, file):
    # Keep the original ZIP64 offsets in a sparse file. ZipFile verifies each member's CRC.
    cache.mkdir(parents=True, exist_ok=True)
    file.truncate(SIZE)

    def put(pair):
        start, end = pair
        data = fetch(cache, start, end).read_bytes()
        if len(data) != end - start or os.pwrite(file.fileno(), data, start) != len(data):
            raise ValueError(f"Bad range at {start}")
        return start, end, hashlib.sha256(data).hexdigest()

    directory = put((DIRECTORY, SIZE))
    with zipfile.ZipFile(file) as archive:
        spans = list(ranges(archive))
    print(len(spans), "ranges,", sum(b - a for a, b in spans), "bytes", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        return [directory, *pool.map(put, spans)]


def hourly(archive, hour, geo):
    # Despite the archive name, the corrected members are miniSEED. The channel
    # code is the same on all four traces. Only the member name identifies the sensor.
    path = name(hour, geo)
    raw = archive.read(path)
    (trace,) = read(io.BytesIO(raw), format="MSEED")
    s = trace.stats
    offset = (s.starttime.datetime - hour).total_seconds()
    if (s.station, s.channel, s.mseed.encoding) != ("ST17", "Geo", "FLOAT32"):
        raise ValueError(f"Unexpected channel in {path}")
    end = (s.endtime.datetime - hour).total_seconds()
    if abs(s.sampling_rate - 1 / 0.0085) > 0.0001 or abs(offset) > 2 or abs(end - 3600) > 2:
        raise ValueError(f"Unexpected time base in {path}")

    # Round each UTC boundary independently. Never difference across a file edge.
    edges = np.rint((np.arange(361) * 10 - offset) * s.sampling_rate).astype(int)
    whole = (edges[:-1] >= 0) & (edges[1:] <= s.npts)
    starts = edges[:-1][whole]
    x = trace.data[starts[0] : edges[1:][whole][-1]].astype(float)
    delta = np.diff(x, prepend=x[0])
    cuts = starts - starts[0]
    delta[cuts] = 0
    rms = np.sqrt(np.add.reduceat(delta**2, cuts) / (np.diff(edges)[whole] - 1))
    blocks = np.full(360, np.nan)
    blocks[whole] = np.where(np.isfinite(rms) & (rms > 0), rms, np.nan)
    details = [
        hour.isoformat(),
        geo,
        s.starttime,
        s.endtime,
        s.sampling_rate,
        s.npts,
        (~whole).sum(),
        (rms == 0).sum(),
        (~np.isfinite(rms)).sum(),
        hashlib.sha256(raw).hexdigest(),
    ]
    return blocks, details


def extract(archive):
    headers = [
        ["hour", "geo", "start", "end", "hz", "samples", "short", "flat", "nonfinite", "sha256"]
    ]
    bins = [["moon", "geo", "minute", "blocks", "log_rms"]]
    for t in moons():
        for g in GEOS:
            records, details = zip(*(hourly(archive, h, g) for h in hours(t)))
            headers.extend(details)
            start = t.minute * 6
            clip = np.concatenate(records)[start : start + 4320].reshape(144, 30)
            for i, block in enumerate(clip):
                x = block[np.isfinite(block)]
                energy = f"{np.log(np.median(x)):.12f}" if len(x) >= 15 else ""
                bins.append([t.date(), g, i * 5 - 360, len(x), energy])
    return headers, bins


def save(name, rows, check):
    path = HERE / name
    stream = io.StringIO()
    csv.writer(stream, lineterminator="\n").writerows(rows)
    data = stream.getvalue().encode()
    if check:
        actual = path.read_bytes()
        if path.suffix == ".gz":
            actual = gzip.decompress(actual)
        if actual != data:
            raise ValueError(f"{name} differs")
    elif path.suffix == ".gz":
        path.write_bytes(gzip.compress(data, mtime=0))
    else:
        path.write_bytes(data)


def rebuild(cache, check):
    with tempfile.TemporaryFile() as fp:
        ranges = download(cache, fp)
        save("lspe-wave-ranges.csv", [["start", "stop_exclusive", "sha256"], *ranges], check)
        with zipfile.ZipFile(fp) as archive:
            headers, bins = extract(archive)
        save("lspe-wave-hours.csv.gz", headers, check)
        save("lspe-wave-bins.csv.gz", bins, check)


def profiles():
    with gzip.open(HERE / "lspe-wave-bins.csv.gz", "rt") as fp:
        rows = csv.DictReader(fp)
        for t in moons():
            day = t.date().isoformat()
            x = np.full((4, 144), np.nan)
            inner = np.zeros(4, dtype=int)
            for g in GEOS:
                for i in range(144):
                    r = next(rows)
                    n = int(r["blocks"])
                    if (r["moon"], int(r["geo"]), int(r["minute"])) != (day, g, i * 5 - 360):
                        raise ValueError(f"Unexpected bin {r}")
                    if not 0 <= n <= 30 or (n >= 15) != bool(r["log_rms"]):
                        raise ValueError(f"Invalid coverage {r}")
                    if n >= 15:
                        x[g - 1, i] = float(r["log_rms"])
                    if 36 <= i < 108:
                        inner[g - 1] += n
            yield day, x, inner
        if next(rows, None) is not None:
            raise ValueError("Unexpected trailing geophone bins")


def median(x, minimum=1):
    values = np.asarray(x)
    valid = values[np.isfinite(values)]
    return np.median(valid) if valid.size >= minimum else np.nan


def formatted(value):
    return f"{value:.10f}" if np.isfinite(value) else ""


def contrasts(data, check):
    sensors = [
        [
            "moon",
            "geo",
            "central_bins",
            "left_bins",
            "right_bins",
            "central_blocks_6h",
            "contrast",
            "two_rise",
        ]
    ]
    results = []
    for day, traces, counts in data:
        scores, rises = [], []
        for g, x, n in zip(GEOS, traces, counts, strict=True):
            left, middle, right = x[:36], x[48:96], x[108:]
            coverage = [np.isfinite(region).sum() for region in (middle, left, right)]
            score = median(middle, 36) - median(np.r_[left, right], 54)
            rise = (
                np.minimum(median(x[42:60]) - median(left), median(x[84:102]) - median(right))
                if n >= 1080
                else np.nan
            )
            scores.append(score)
            rises.append(rise)
            sensors.append([day, g, *coverage, n, formatted(score), formatted(rise)])
        results.append(
            [
                day,
                np.isfinite(scores).sum(),
                np.sum(np.array(scores) > 0),
                median(scores, 3),
                median(rises, 3),
            ]
        )

    def rank(i, score):
        if not np.isfinite(score):
            return ""
        return 1 + sum(r[i] > score for r in results)

    summary = [["moon", "geophones", "positive", "contrast", "rank", "two_rise", "rise_rank"]]
    for day, valid, positive, score, rise in results:
        summary.append(
            [day, valid, positive, formatted(score), rank(3, score), formatted(rise), rank(4, rise)]
        )
    save("lspe-wave-geo.csv", sensors, check)
    save("lspe-wave.csv", summary, check)
    april = results[-1]
    controls = [r[3] for r in results[:-1] if np.isfinite(r[3])]
    passed = april[2] >= 3 and april[3] > 0 and bool(controls) and april[3] > max(controls)
    print(
        "April contrast",
        formatted(april[3]),
        "eligible controls",
        len(controls),
        "pass",
        bool(passed),
    )


def timing(day, traces, check):
    with gzip.open(HERE.parent / "transit-input.csv.gz", "rt") as fp:
        (row,) = (r for r in csv.reader(fp) if r[:3] == [day, "15", "energy"])
    reference = np.array([v or np.nan for v in row[4:]], dtype=float)[36:108]
    rows = [
        ["delay_minutes", "median_r", *(f"geo{g}_r" for g in GEOS), *(f"geo{g}_bins" for g in GEOS)]
    ]
    scores = {}
    for delay in range(-60, 61, 5):
        start = 36 + delay // 5
        rs, counts = [], []
        for x in traces[:, start : start + 72]:
            both = np.isfinite(reference) & np.isfinite(x)
            n = int(both.sum())
            a, b = reference[both], x[both]
            valid = n >= 54 and np.ptp(a) > 0 and np.ptp(b) > 0
            rs.append(np.corrcoef(a, b)[0, 1] if valid else np.nan)
            counts.append(n)
        value = median(rs, 3)
        if np.isfinite(value):
            scores[delay] = value
        rows.append([delay, formatted(value), *map(formatted, rs), *counts])
    save("lspe-wave-shifts.csv", rows, check)
    if not scores:
        print("Timing unavailable")
        return
    delay = max(scores, key=scores.get)
    passed = scores[delay] >= 0.5 and abs(delay - 12) <= 10
    print("April delay", delay, "minutes, r", formatted(scores[delay]), "pass", bool(passed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cache", type=Path, help="Rebuild bins from the archive in this cache")
    args = parser.parse_args()
    if args.cache:
        rebuild(args.cache, args.check)
    data = list(profiles())
    contrasts(data, args.check)
    day, traces, _ = data[-1]
    if len(data) != 8 or day != "1977-04-04":
        raise ValueError("Expected September 1976 through April 1977")
    timing(day, traces, args.check)
