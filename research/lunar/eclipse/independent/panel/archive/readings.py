"""Reopen the PSE tapes for the dust detector's other three channels."""

import csv
import gzip
import io
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANEL = HERE.parent
BASE = PANEL.parent
sys.path.insert(0, str(BASE))
import shield_raw

CHANNELS = {83: "AX1", 30: "AX2", 56: "AX3"} | shield_raw.SOLAR
RESTART = {"site": "14", "file": "p14s/pse.a14.11.38", "md5": "4a24e59294f293ad391590778ae4b3e4",
           "begin": "1976-02-19T02:46:00", "end": "1976-02-20T00:00:00"}


def inputs():
    with (BASE.parent / "moons.csv").open() as fp:
        times = {r["full_moon_ut"][:10]: datetime.fromisoformat(r["full_moon_ut"]) for r in csv.DictReader(fp)}
    for directory, table, filename in [(BASE, "optical-tapes.csv", "optical-raw.csv.gz"),
                                       (BASE, "shield-tapes.csv", "shield-raw.csv.gz"),
                                       (PANEL, "tapes.csv", "partial.csv.gz")]:
        with (directory / table).open() as fp:
            index = list(csv.DictReader(fp))
        with gzip.open(directory / filename, "rt") as fp:
            reference = [tuple(row) for row in csv.reader(fp)
                         if row[1] in ("14", "15") and row[3] in shield_raw.SOLAR.values()]
        for day, site in sorted({r[:2] for r in reference}):
            data = list(shield_raw.extract(index, int(site), times[day], CHANNELS))
            existing = [tuple(map(str, r)) for r in data if r[3] in shield_raw.SOLAR.values()]
            if sorted(existing) != sorted(r for r in reference if r[:2] == (day, site)):
                raise ValueError(f"Optical stream changed on {day} at {site}")
            yield from (r for r in data if r[3] not in shield_raw.SOLAR.values())
    yield from shield_raw.extract([RESTART], 14, datetime(1976, 2, 19, 9), CHANNELS)


if __name__ == "__main__":
    shield_raw.fetch(RESTART)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["date", "site", "utc", "channel", "count", "frame", "tape"])
    writer.writerows(inputs())
    (HERE / "temperatures.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))
