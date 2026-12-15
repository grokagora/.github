# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["obspy==1.5.2", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Apply the fixed Apollo templates and source tests to the transfer dates."""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime
from functools import lru_cache
from itertools import groupby
from pathlib import Path

from obspy import UTCDateTime, read

from acquire import CACHE
from dates import DATES, DAYS, KNOWN

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import signal_a7
from coda import template
from earlier.run import OUTPUT, assess
from run import PICKS, events, examine, save
from signal_a7 import CHANNELS, normalized, seconds, station_curve, templates
from specificity.run import LAG, compare, library, record, segments

pds_trace = signal_a7.trace


@lru_cache(maxsize=2)
def daily(group, day):
    path = CACHE / f"{group}-{day}.mseed"
    if not path.stat().st_size:
        return ()
    start = UTCDateTime(datetime.strptime(day, "%Y-%j"))
    # Bulk reads can include a fraction of the neighboring UTC day.
    return read(str(path), format="MSEED", starttime=start + 10, endtime=start + 86390)


def trace(day, station, channel):
    if day not in DATES:
        return pds_trace(day, station, channel)
    group = "screen" if station in ("15", "16") else "followup"
    traces = [t for t in daily(group, day)
              if t.stats.station == "S" + station and t.stats.channel == channel.upper()]
    return traces[0] if len(traces) == 1 else None


def rows(name):
    with (HERE / name).open() as source:
        return list(csv.DictReader(source))


def screen(stack, check):
    coverage, choices, matches = [], [], []
    catalog = list(events())
    controls = {key[:8]: key for key in KNOWN}
    for day in DATES:
        cycle, group = DAYS.get(day, ("", "known"))
        row, selected, labels = examine(day, stack, catalog, controls.get(day))
        coverage.append((cycle, group, *row))
        choices.extend((cycle, group, *r) for r in selected)
        matches.extend((cycle, group, *r) for r in labels)
    prefix = ("cycle", "group")
    save("transfer/coverage.csv", (*prefix, "day", "joint_s", "s15_n", "s16_n"), coverage, check)
    save("transfer/picks.csv", (*prefix, *PICKS), choices, check)
    save("transfer/catalog.csv", (*prefix, "event", "label", *PICKS), matches, check)


def followup(stack, check):
    by_day = defaultdict(list)
    for row in rows("picks.csv") + rows("catalog.csv"):
        if row["pass_screen"] == "1":
            by_day[row["day"]].append(row)
    coda = {s: template(s) for s in CHANNELS}
    output = []
    for day, peaks in sorted(by_day.items()):
        a, b = [station_curve(day, s, stack[s]) for s in ("12", "14")]
        late = {s: station_curve(day, s, ref) for s, ref in coda.items()}
        for row in peaks:
            values = dict(zip(OUTPUT, assess(row, a, b, late), strict=True))
            for decision, prefix in (("three_stations", ""), ("four_stations", "four_")):
                if values[decision]:
                    n = values[prefix + "shifts"]
                    high = values[prefix + "at_least_as_high"]
                    values[decision] = int((1 + high) / (1 + n) <= .05 / 108)
            key = row["cycle"], row["group"], row.get("event", ""), row.get("label", "")
            output.append((*key, *(row[h] for h in PICKS), *values.values()))
    header = ("cycle", "group", "event", "label", *PICKS, *OUTPUT)
    save("transfer/scores.csv", header, output, check)
    return [dict(zip(header, row, strict=True)) for row in output]


def specificity(scores, check):
    queries = {}
    for row in scores:
        if not row["three_stations"]:
            continue
        key = row["day"], row["anchor_s"]
        data = segments(record(key[0]), float(key[1]), 0)
        if data is not None:
            queries[key] = normalized(data)
    output = []
    if queries:
        for day, items in groupby(library(), key=lambda item: item[0][:8]):
            data = record(day)
            for event, source in items:
                ref = segments(data, seconds(event), LAG)
                for key, query in queries.items():
                    result = [""] * 5 if ref is None else compare(query, ref)
                    output.append((*key, event, source, *result))
    header = ("day", "anchor_s", "event", "source", "lag", "sign", "early", "late", "mean")
    save("transfer/sources.csv", header, output, check)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stage", choices=("all", "screen", "followup"), default="all")
    args = parser.parse_args()
    stack, _ = templates()
    signal_a7.trace = trace
    try:
        if args.stage in ("all", "screen"):
            screen(stack, args.check)
        if args.stage in ("all", "followup"):
            specificity(followup(stack, args.check), args.check)
    finally:
        signal_a7.trace = pds_trace


if __name__ == "__main__":
    main()
