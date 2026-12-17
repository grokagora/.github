"""Replay the raw heat-flow timing test and 90-day scan fixed in thermal-plan.md."""

import argparse
import csv
import hashlib
import io
import subprocess
from bisect import bisect_left
from datetime import date, datetime, timedelta
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
PDS = "https://pds-geosciences.wustl.edu/lunar"
SHA256 = {
    15: "78ca9a5b2dd70d649c4f066aec958e60e2e322bf4db633892892d494b7022603",
    17: "b3d36bf3c153dcc4add2c00932cf44ee6900ebfa12cacb06ee85c7ff1521d2c9",
}
MOON = datetime(1975, 5, 25, 5, 50)
RETURN = {15: datetime(1975, 5, 25, 6, 55, 53), 17: datetime(1975, 5, 25, 7, 9, 35)}
DELAY = datetime(1975, 5, 25, 6, 58, 1)
NIGHT, DAY = date(1975, 5, 10), date(1975, 5, 22)


def contrast(times, values, center):
    medians = []
    for lo, hi, need in ((-20, 20, 3), (-300, -180, 10), (180, 300, 10)):
        a = bisect_left(times, center + timedelta(minutes=lo))
        b = bisect_left(times, center + timedelta(minutes=hi))
        if b - a < need:
            return None
        medians.append(median(values[a:b]))
    return medians[0] - max(medians[1:])


def daily(series, start=date(1975, 4, 2)):
    """Yield UTC date, eligible grid count, earliest peak time and score for each day."""
    channels = [tuple(zip(*sorted(points))) or ((), ()) for points in series]
    first = datetime.combine(start, datetime.min.time())
    for offset in range(90):
        day = first + timedelta(days=offset)
        count = 0
        peak = score = None
        for minute in range(0, 1440, 10):
            t = day + timedelta(minutes=minute)
            scores = [contrast(times, values, t) for times, values in channels]
            if None in scores:
                continue
            count += 1
            if score is None or min(scores) > score:
                peak, score = t, min(scores)
        yield day.date(), count, peak, score


def records(site, cache):
    name = f"a{site}_hfe_1975_l1_arcsav_1.tab"
    url = f"{PDS}/urn-nasa-pds-a{site}hfe_raw_arcsav/data/{name}"
    raw = (
        (cache / name).read_bytes()
        if cache
        else subprocess.check_output(["curl", "-fsSL", "--retry", "3", url])
    )
    if hashlib.sha256(raw).hexdigest() != SHA256[site]:
        raise ValueError(f"Changed NASA table {name}")
    header, offsets, *rows = raw.splitlines()
    for probe, base in ((1, 728), (2, 840)):
        # PDS groups 14 and 16 each contain one ERT and four measurements.
        a, b = base + 24, base + 40
        channels = tuple(header[i : i + 5].decode().strip() for i in (a, b))
        delay = timedelta(milliseconds=int(offsets[b : b + 5]))
        points = []
        for row in rows:
            if any(row[i : i + 1] != b"-" for i in (base + 22, a + 6, b + 6)):
                continue
            stamp = row[base : base + 21].strip()
            x, y = int(row[a : a + 5]), int(row[b : b + 5])
            if stamp == b"9999" or -9 in (x, y):
                continue
            if not (0 <= x <= 8191 and 0 <= y <= 8191):
                raise ValueError(f"Invalid 13-bit reading in {name}")
            time = datetime.strptime(stamp.decode(), "%Y-%jT%H:%M:%S.%f") + delay
            points.append((time, x, y))
        yield probe, channels, sorted(points)


def controls(points):
    for day in (NIGHT, DAY):
        values = [(x, y) for t, x, y in points if t.date() == day]
        if len(values) < 30:
            raise ValueError(f"Insufficient control coverage on {day}")
        yield len(values), *map(median, zip(*values))


def utc(t):
    return t.isoformat() + "Z" if t else ""


def number(value):
    return f"{value:.10f}" if value is not None else ""


def limits(probe, names, period, points):
    for i, name in enumerate(names, 1):
        values = [p[i] for p in points]
        # Check for digital rails and abrupt jumps. Keep these data in the test.
        steps = [
            abs(b[i] - a[i]) for a, b in pairwise(points) if b[0] - a[0] < timedelta(minutes=8)
        ]
        yield (
            probe,
            name,
            period,
            len(values),
            min(values),
            max(values),
            values.count(0),
            values.count(8191),
            max(steps),
            sum(d >= 4096 for d in steps),
        )


def tables(cache):
    coverage, timing, refs, window, ranges, series = [], [], [], [], [], []
    for site, contact in RETURN.items():
        for probe, (a, b), points in records(site, cache):
            target = [(t, x, y) for t, x, y in points if abs(t - MOON) <= timedelta(hours=4)]
            dt = [(t - contact).total_seconds() for t, _, _ in target]
            before = max((d for d in dt if d < 0), default=None)
            after = min((d for d in dt if d > 0), default=None)
            ok = (
                before is not None
                and after is not None
                and before >= -600
                and after <= 600
                and min(dt) < -3600
                and max(dt) > 3600
            )
            coverage.append(
                (site, probe, a, b, len(points), len(dt), utc(contact), before, after, int(ok))
            )
            if site == 17:
                continue

            (n1, x1, y1), (n0, x0, y0) = controls(points)
            dx, dy = x1 - x0, y1 - y0
            scale = dx * dx + dy * dy
            if not scale:
                raise ValueError(f"No control separation for probe {probe}")
            refs.append((probe, a, b, n1, x1, y1, n0, x0, y0, scale))
            ranges.extend(limits(probe, (a, b), "all", points))
            ranges.extend(limits(probe, (a, b), "window", target))
            # The medians can be half counts. Keep exact ratios for tied daily contrasts.
            scores = {
                t: Fraction((x - x0) * dx + (y - y0) * dy) / Fraction(scale) for t, x, y in points
            }
            if len(scores) != len(points):
                raise ValueError(f"Repeated timestamp at probe {probe}")
            series.append(scores.items())
            window.extend((probe, utc(t), x, y, number(scores[t])) for t, x, y in target)
            high = max(scores[t] for t, _, _ in target)
            peaks = [t for t, _, _ in target if scores[t] == high]
            start, end = peaks[0], peaks[-1]
            mid = start + (end - start) / 2
            error, baseline = (mid - contact).total_seconds(), (mid - DELAY).total_seconds()
            timing.append(
                (
                    probe,
                    number(high),
                    utc(start),
                    utc(end),
                    utc(mid),
                    error,
                    baseline,
                    int(abs(error) <= 600) if ok else "",
                )
            )

    yield (
        "coverage",
        "site probe x y valid_total valid_window exit_utc before_s after_s eligible",
        coverage,
    )
    yield "controls", "probe x y night_n night_x night_y day_n day_x day_y length_squared", refs
    yield (
        "ranges",
        "probe channel period n low high n_zero n_8191 max_step_lt8min steps_ge4096_lt8min",
        ranges,
    )
    yield "window", "probe utc x y index", window
    yield "timing", "probe peak first_utc last_utc mid_utc local_error_s delay_error_s hit", timing

    days = list(daily(series))
    ordered = sorted((s for _, _, _, s in days if s is not None), reverse=True)
    rows = []
    for day, count, peak, score in days:
        rank = ordered.index(score) + 1 if count else ""
        rows.append((day, count, utc(peak), number(score), rank))
        if day == MOON.date():
            passed = (
                rank == 1
                and ordered.count(score) == 1
                and score >= Fraction(3, 10)
                and abs(peak - RETURN[15]) <= timedelta(minutes=90)
            )
            print("May 25", f"rank {rank}/{len(ordered)}", utc(peak), number(score), "pass", passed)
    print("Both heat-flow probes within ten minutes", all(row[-1] == 1 for row in timing))
    yield "days", "date eligible peak_utc contrast rank", rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="directory with the two NASA Mode 1 tables")
    parser.add_argument("--check", action="store_true", help="compare CSVs without rewriting")
    args = parser.parse_args()
    for name, header, rows in tables(args.cache):
        path = HERE / f"hfe-{name}.csv"
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        if args.check:
            if path.read_text() != out.getvalue():
                raise ValueError(f"Results differ in {path.name}")
        else:
            path.write_text(out.getvalue())
