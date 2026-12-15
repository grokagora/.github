# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Check the November lead against other recording days and two event lists."""

import argparse
from datetime import datetime, timedelta

import numpy as np

from sensitivity import ANCHOR, DAY, observed, save_local, trace
from schedule import DATES
from catalog import catalogs


def duplicates():
    for station in ("12", "14", "15", "16"):
        time, raw, *_ = observed(DAY, station, "mh2", ANCHOR)
        snippets = []
        for start in (120, 660):
            for t in range(start, start + 480, 30):
                segment = raw[(time >= t) & (time < t + 30)]
                if len(segment) >= 190 and np.ptp(segment) > 0 and min(segment) >= 0:
                    snippets.append(segment.astype("<i2").tobytes())
        hits = 0
        days = 0
        for other in DATES:
            if other == DAY:
                continue
            record = trace(other, station, "mh2")
            if record is None:
                continue
            days += 1
            samples = record.data.astype("<i2").tobytes()
            hits += sum(snippet in samples for snippet in snippets)
        yield station, len(snippets), days, hits


def matches():
    anchor = datetime.strptime(DAY, "%Y-%j") + timedelta(seconds=ANCHOR)
    begin, finish = (anchor + timedelta(seconds=t) for t in (120, 1140))
    for src, table in catalogs():
        nearby = min(table, key=lambda x: abs(x[0] - anchor))
        for row in table:
            start, end, key, label = row
            overlap = start <= finish and end >= begin
            if row == nearby or overlap:
                yield (src, key, label, start.strftime("%Y-%j-%H%M"), end.strftime("%Y-%j-%H%M"),
                       f"{(start - anchor).total_seconds():.3f}", int(overlap))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save_local("duplicates.csv", ("station", "snippets", "days", "hits"), duplicates(), args.check)
    header = ("catalog", "id", "type", "start", "end", "offset_s", "overlap")
    save_local("overlaps.csv", header, matches(), args.check)


if __name__ == "__main__":
    main()
