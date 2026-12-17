"""Count independent Grade A detections at each full moon and shifted controls."""

import argparse
import csv
import hashlib
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
URL = "https://data.caltech.edu/api/records/d7mk4-f8t44/files/GradeA_thermal_mq_catalog_final.csv/content"
MD5 = "b17645fb59c08f9f0a6a3c2e723ba13f"


def events(path):
    if hashlib.md5(path.read_bytes()).hexdigest() != MD5:
        raise ValueError(f"Expected Caltech v2 Grade A file from {URL}")
    arrivals = defaultdict(dict)
    with path.open() as stream:
        for row in csv.DictReader(stream):
            group = arrivals[row["evid"]]
            sensor = row["geophone"]
            if sensor in group:
                raise ValueError("Duplicate event and sensor")
            group[sensor] = datetime.fromisoformat(row["ft_arrival_time"])
    for event, group in arrivals.items():
        times = sorted(group.values())
        start = times[0]
        yield event, start + timedelta(seconds=median((t - start).total_seconds() for t in times))


def count(stamps):
    with (HERE.parent / "moons.csv").open() as stream:
        for row in csv.DictReader(stream):
            moon = datetime.fromisoformat(row["full_moon_ut"])
            if not "1976-09" <= row["full_moon_ut"] < "1977-05":
                continue
            for days in [-2, -1, 0, 1, 2]:
                center = moon + timedelta(days=days)
                lo, hi = center - timedelta(hours=2), center + timedelta(hours=2)
                found = sorted(key for key, stamp in stamps if lo <= stamp < hi)
                yield [moon.date(), days, lo.isoformat(), hi.isoformat(), len(found), " ".join(found)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = [["moon", "days", "start", "end", "events", "ids"], *count(list(events(args.source)))]
    path = HERE / "lspe-counts.csv"
    if args.check:
        with path.open() as stream:
            if list(csv.reader(stream)) != [list(map(str, r)) for r in rows]:
                raise ValueError("Event counts differ")
    else:
        with path.open("w") as stream:
            csv.writer(stream, lineterminator="\n").writerows(rows)
