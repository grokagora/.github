"""Independently verify both thermal tests from cached PDS tables, using exact scores."""

import argparse
import csv
import hashlib
from collections import defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from itertools import chain
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
HFE = {
    15: "78ca9a5b2dd70d649c4f066aec958e60e2e322bf4db633892892d494b7022603",
    17: "b3d36bf3c153dcc4add2c00932cf44ee6900ebfa12cacb06ee85c7ff1521d2c9",
}
STEP = timedelta(minutes=10)
ECLIPSE = datetime(1975, 5, 25, 5, 50)
EXITS = {12: "06:51:10", 15: "06:55:53", 17: "07:09:35"}


def check(file, expected):
    with (HERE / file).open() as fp:
        rows = csv.reader(fp)
        next(rows)
        for actual, wanted in zip(rows, expected, strict=True):
            for x, y in zip(actual, wanted, strict=True):
                if str(y) == x or (isinstance(y, (int, float)) and float(x) == y):
                    continue
                raise ValueError(f"{file} mismatch: {actual} vs {wanted}")


def source(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Source mismatch in {path.name}")
    # Locate channel fields by name rather than fixed byte offsets.
    header, delays, *lines = raw.decode("ascii").splitlines()
    labels = " ".join(header.split()).replace("year day hr:mn:sc.ms", "utc").split()
    if len(labels) != len(delays.split()):
        raise ValueError(f"Header mismatch in {path.name}")
    return labels, delays.split(), map(str.split, lines)


def stamp(text):
    day = datetime(1975, 1, 1) + timedelta(days=int(text[5:8]) - 1)
    return datetime.fromisoformat(str(day.date()) + text[8:])


def heat(cache, site):
    path = cache / f"a{site}_hfe_1975_l1_arcsav_1.tab"
    labels, delays, rows = source(path, HFE[site])
    columns = [(labels.index(x), labels.index(y)) for x, y in (("DH14", "DH34"), ("DH16", "DH36"))]
    points = [{}, {}]
    for row in rows:
        for i, (a, b) in enumerate(columns):
            t = a - 2
            if row[t + 1] + row[a + 1] + row[b + 1] != "---" or row[t] == "9999":
                continue
            pair = int(row[a]), int(row[b])
            if -9 in pair:
                continue
            when = stamp(row[t]) + timedelta(milliseconds=int(delays[b]))
            points[i][when] = pair
    return points


def cups(cache):
    points = {}
    with (HERE / "sws-sources.csv").open() as fp:
        hashes = {r["file"]: r["sha256"] for r in csv.DictReader(fp)}
    for day in range(93, 183):
        name = f"a12_sws_1975{day:03}_l1_arcsav_w.tab"
        labels, delays, rows = source(cache / name, hashes[name])
        offsets = {
            i: timedelta(milliseconds=int(delays[i]))
            for i, tag in enumerate(labels)
            if tag == "DW-14"
        }
        if len(offsets) != 8:
            raise ValueError(f"Expected eight DW-14 readings per record in {name}")
        for row in rows:
            if row[1] != "-" or row[0] == "9999":
                continue
            start = stamp(row[0])
            for i, delta in offsets.items():
                if row[i + 1] != "-" or row[i] == "-9":
                    continue
                value = (int(row[i]),)
                if points.setdefault(start + delta, value) != value:
                    raise ValueError("Conflicting DW-14 readings")
    return points


def project(points):
    controls = []
    for day in (10, 22):
        sample = [v for t, v in points.items() if t.month == 5 and t.day == day]
        if len(sample) < 30:
            raise ValueError("Insufficient control data")
        controls.append((len(sample), *map(median, zip(*sample))))
    night, day = controls
    # Double each component so even half-count medians give integer dot products.
    axis = [int(2 * (n - d)) for n, d in zip(night[1:], day[1:])]
    denom = sum(v * v for v in axis)
    if denom == 0:
        raise ValueError("Flat controls")
    values = {
        t: sum(int(2 * (x - d)) * a for x, d, a in zip(row, day[1:], axis))
        for t, row in points.items()
    }
    return night, day, values, denom


def scan(values, denom, first):
    # A half-open window spanning complete ten-minute bins includes its lower bound.
    bins = defaultdict(list)
    for t, x in values.items():
        bins[(t - first) // STEP].append(x)
    scores = {}
    for k in range(90 * 144):
        left, middle, right = (
            list(chain.from_iterable(bins[i] for i in range(k + a, k + b)))
            for a, b in ((-30, -18), (-2, 2), (18, 30))
        )
        if min(len(left), len(right)) < 10 or len(middle) < 3:
            continue
        diff = median(middle) - max(median(left), median(right))
        scores[k] = Fraction(int(diff * 2), denom * 2)
    return scores


def rounded(x):
    return float(round(x, 10))


def utc(t):
    return t.isoformat() + "Z"


def days(instrument, channels):
    first = datetime(1975, 4, 3 if instrument == "sws" else 2)
    grids = [scan(values, scale, first) for values, scale in channels]
    common = set.intersection(*(set(g) for g in grids))
    scores = {k: min(g[k] for g in grids) for k in common}
    daily = []
    for i in range(90):
        day = (first + 144 * i * STEP).date()
        valid = [k for k in range(144 * i, 144 * i + 144) if k in scores]
        if not valid:
            daily.append((day, 0, "", None))
            continue
        k = max(valid, key=scores.get)
        daily.append((day, len(valid), utc(first + STEP * k), scores[k]))
    ranked = sorted((s for _, _, _, s in daily if s is not None), reverse=True)
    rows = []
    for day, n, peak, score in daily:
        head = (day, n, peak, rounded(score) if n else "")
        rank = ranked.index(score) + 1 if n else ""
        rows.append((*head, rank) if instrument == "hfe" else head)
        if day == ECLIPSE.date():
            result = f"{peak} contrast {head[-1]}, rank {rank}/{len(ranked)}"
    check("hfe-days.csv" if instrument == "hfe" else "sws-daily.csv", rows)
    print(f"Verified {instrument}, {len(common)} eligible grids, {result}")


def verify(hfe, sws):
    coverage, controls, timing, samples, channels = [], [], [], [], []
    for site, data in ((17, heat(hfe, 17)), (15, heat(hfe, 15)), (12, [cups(sws)])):
        exit_time = datetime.fromisoformat("1975-05-25T" + EXITS[site])
        for probe, points in enumerate(data, 1):
            window = sorted(t for t in points if abs(t - ECLIPSE) <= 24 * STEP)
            gaps = [(t - exit_time).total_seconds() for t in window]
            before, after = max(d for d in gaps if d < 0), min(d for d in gaps if d > 0)
            ok = gaps[0] < -3600 and gaps[-1] > 3600 and before >= -600 and after <= 600
            names = ("DH14", "DH34") if probe == 1 else ("DH16", "DH36")
            if site != 12:
                coverage.append(
                    (
                        site,
                        probe,
                        *names,
                        len(points),
                        len(window),
                        utc(exit_time),
                        before,
                        after,
                        int(ok),
                    )
                )
            if site == 17:
                continue
            night, day, values, denom = project(points)
            high = max(values[t] for t in window)
            tops = [t for t in window if values[t] == high]
            mid = tops[0] + (tops[-1] - tops[0]) / 2
            times = tuple(map(utc, (tops[0], tops[-1], mid)))
            error = (mid - exit_time).total_seconds()
            delay = (mid - datetime(1975, 5, 25, 6, 58, 1)).total_seconds()
            test = (error, delay, int(abs(error) <= 600) if ok else "")
            peak = rounded(Fraction(high, denom))
            rows = [(utc(t), *points[t], rounded(Fraction(values[t], denom))) for t in window]
            if site == 12:
                check("sws-window.csv", rows)
                check(
                    "sws-timing.csv",
                    [(night[1], day[1], len(window), before, after, *times, peak, *test)],
                )
                days("sws", [(values, denom)])
            else:
                channels.append((values, denom))
                samples.extend((probe, *row) for row in rows)
                controls.append((probe, *names, *night, *day, denom / 4))
                timing.append((probe, peak, *times, *test))
    check("hfe-coverage.csv", sorted(coverage))
    check("hfe-controls.csv", controls)
    check("hfe-window.csv", samples)
    check("hfe-timing.csv", timing)
    days("hfe", channels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hfe", required=True, type=Path, help="directory with two HFE .tab files")
    parser.add_argument("--sws", required=True, type=Path, help="directory with 90 SWS .tab files")
    args = parser.parse_args()
    verify(args.hfe, args.sws)
