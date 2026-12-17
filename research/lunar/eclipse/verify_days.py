"""Replay the continuous eclipse rankings from the released half-hour summaries.

This independent, standard-library calculation starts after feature extraction.
It checks the time grid, site eligibility, daily peaks, ranks and target timing.
It cannot verify raw data acquisition, clock alignment or the features themselves.
"""

import argparse
import csv
import gzip
import math
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import median

FIRST = date(1974, 1, 1)
LAST = date(1977, 9, 30)
SITES = ("14", "15", "16")
METHODS = ("search", "second", "adjacent", "uniform", "energy", "band")
WINGS = (7, 8, 9, 14, 15, 16)
INNER = (WINGS, WINGS, WINGS, range(8, 16), range(6, 18), range(7, 17))
OUTER = (0, 1, 2, 3, 4, 5, 18, 19, 20, 21, 22, 23)
# Independent transcription of the NASA maxima (UT) from moons.csv.
TOTALS = (
    datetime(1974, 11, 29, 15, 13, 22),
    datetime(1975, 5, 25, 5, 48, 1),
    datetime(1975, 11, 18, 22, 23, 26),
)
PARTIAL = datetime(1974, 6, 4, 22, 15, 59)


def load(path, start, end):
    origin = datetime.combine(start, datetime.min.time())
    size = ((end - start).days + 1) * 48
    slots = {
        (origin + timedelta(minutes=30 * i)).isoformat(timespec="minutes"): i for i in range(size)
    }
    series = {site: [None] * size for site in SITES}
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", newline="") as fp:
        rows = csv.reader(fp)
        if next(rows) != ["utc", "station", "blocks", *METHODS]:
            raise ValueError(f"Unexpected columns in {path.name}")
        for utc, site, blocks, *values in rows:
            if utc not in slots or site not in series or len(values) != len(METHODS):
                raise ValueError(f"Unexpected record at {utc} S{site}")
            i = slots[utc]
            if series[site][i] is not None:
                raise ValueError(f"Duplicate record at {utc} S{site}")
            count = int(blocks)
            scores = tuple(float(v) if v else None for v in values)
            if not 0 <= count <= 180 or any(
                v is not None and (not count or not math.isfinite(v) or v < 0) for v in scores
            ):
                raise ValueError(f"Invalid record at {utc} S{site}")
            series[site][i] = (count, scores)
    for site, data in series.items():
        if None in data:
            when = origin + timedelta(minutes=30 * data.index(None))
            raise ValueError(f"Missing record at {when} S{site}")
    return list(slots), list(series.values())


def contrast(values, inner):
    a = [values[i] for i in inner if values[i] is not None]
    b = [values[i] for i in OUTER if values[i] is not None]
    if not a or not b:
        return 0.0
    high, low = median(a), median(b)
    return (high - low) / (high + low + 1e-8)


def site_scores(window):
    counts, features = zip(*window)
    center = sum(counts[6:18])
    if center < 1080 or sum(counts) - center < 1080:
        return None
    return [contrast(values, inner) for values, inner in zip(zip(*features), INNER, strict=True)]


def replay(slots, sites):
    counts = {ts[:10]: 0 for ts in slots[::48]}
    peaks = {method: {} for method in METHODS}
    for i in range(12, len(slots) - 11):
        scores = [s for series in sites if (s := site_scores(series[i - 12 : i + 12])) is not None]
        if len(scores) < 2:
            continue
        stamp = slots[i]
        day = stamp[:10]
        counts[day] += 1
        for method, values in zip(METHODS, zip(*scores), strict=True):
            if method in ("search", "second", "uniform"):
                value = median(values)
            else:
                value = sum(values) / len(values)
            score = f"{value:.8f}"
            old = peaks[method].get(day)
            # Strict improvement keeps the earlier center after rounding.
            if old is None or float(score) > float(old[1]):
                peaks[method][day] = (stamp, score)
    result = {}
    for method, winners in peaks.items():
        order = sorted(winners, key=lambda d: (-float(winners[d][1]), d))
        ranks = {d: str(i) for i, d in enumerate(order, 1)}
        for day, count in counts.items():
            stamp, score = winners.get(day, ("", ""))
            result[day, method] = (str(count), stamp, score, ranks.get(day, ""))
    print(
        f"{sum(counts.values()):,} eligible centers of {len(slots) - 23:,}, "
        f"{sum(c > 0 for c in counts.values()):,} ranked dates of {len(counts):,}."
    )
    return result


def compare(path, result):
    unseen = set(result)
    with path.open(newline="") as fp:
        rows = csv.reader(fp)
        if next(rows) != ["day", "method", "eligible", "peak", "score", "rank"]:
            raise ValueError(f"Unexpected columns in {path.name}")
        for day, method, *actual in rows:
            key = day, method
            if key not in unseen:
                raise ValueError(f"Unexpected or repeated daily row {key}")
            if tuple(actual) != result[key]:
                raise ValueError(f"{key} expected {result[key]}, got {actual}")
            unseen.remove(key)
    if unseen:
        raise ValueError(f"Missing {len(unseen)} daily rows, including {min(unseen)}")
    print(f"Matched {len(result):,} daily rows.")


def report(result):
    targets = [t for t in (*TOTALS, PARTIAL) if (t.date().isoformat(), "search") in result]
    if not targets:
        return
    totals = {t.date().isoformat() for t in TOTALS}
    for method in METHODS:
        found = []
        print(method)
        for target in targets:
            day = target.date().isoformat()
            _, peak, score, rank = result[day, method]
            if not peak:
                print(f"  {day} ineligible")
                continue
            seconds = int((datetime.fromisoformat(peak) - target).total_seconds())
            print(f"  {day} rank {rank}, peak {peak[11:]} UTC, score {score}, error {seconds:+d} s")
            if target in TOTALS:
                found.append((int(rank), abs(seconds)))
        if len(found) == 3:
            last = max(rank for rank, _ in found)
            print(f"  Last total at rank {last}, {last - 3} other dates inspected.")
        if all(t in targets for t in TOTALS):
            top = sum(rank <= 10 for rank, _ in found)
            timed = sum(error <= 1800 for _, error in found)
            print(f"  {top}/3 totals in top ten, {timed}/3 within 30 minutes.")
            others = [
                (int(row[3]), day)
                for (day, m), row in result.items()
                if m == method and day not in totals and row[3]
            ]
            if others:
                rank, day = min(others)
                print(f"  Highest non-total {day} at rank {rank}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path(__file__).parent)
    parser.add_argument("--start", type=date.fromisoformat, default=FIRST)
    parser.add_argument("--end", type=date.fromisoformat, default=LAST, help="Last day, inclusive")
    args = parser.parse_args()
    if not FIRST <= args.start <= args.end <= LAST:
        parser.error("Dates must be in chronological order within January 1974 to September 1977")
    path = args.directory / "halfhours.csv.gz"
    if not path.exists():
        path = args.directory / "halfhours.csv"
    slots, sites = load(path, args.start, args.end)
    result = replay(slots, sites)
    compare(args.directory / "days.csv", result)
    report(result)


if __name__ == "__main__":
    main()
