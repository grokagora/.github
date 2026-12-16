"""Replay passive-station tests at each frozen time, without adjusting the lag."""

import argparse
import sys
import time
from collections import defaultdict
from datetime import datetime

import numpy as np
from obspy import read

from acquire_checks import path
from scan_gap import HERE, lookup, records, save, signal_a7, stacks
sys.path.insert(0, str(HERE.parent))
from followup import ID, TAIL, TESTS, evaluate, station_curve, valid
from train import rows


def load(tape, stream):
    deadline = time.monotonic() + (900 if stream else 0)
    while not tape.exists() and time.monotonic() < deadline:
        time.sleep(1)
    if tape.stat().st_size == 0:
        return None
    return read(str(tape), format="MSEED")


def run(stream):
    tests = {k: stacks(*spec)[0] for k, spec in TESTS.items()}
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows(HERE / "challenge.csv"):
        groups[row["day"]][row["family"]].append(row)
    for day, by_family in groups.items():
        data = load(path("long", day), stream)
        when = datetime.strptime(day, "%Y-%j").date()
        signal_a7.trace = lookup(data, when) if data else lambda *_: None
        for kind, (stations, channels, intervals) in TESTS.items():
            signal_a7.CHANNELS = dict.fromkeys(stations, channels)
            wave = records(day, stations)
            masks = [valid(rec) for rec in wave]
            for family, entries in by_family.items():
                curves = np.stack([station_curve(rec, mask, site, family, intervals, tests[kind])
                                   for site, rec, mask in zip(stations, wave, masks, strict=True)])
                for row in entries:
                    result = evaluate(row, curves)
                    count, high, _, ok = result[-4:]
                    main = int(bool(ok) and (1 + high)*1600 <= count + 1)
                    strict = int(bool(ok) and (1 + high)*3840 <= count + 1)
                    yield kind, (*result[:-1], main, strict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stream", action="store_true")
    args = parser.parse_args()
    outcomes = defaultdict(list)
    for key, entry in run(args.stream):
        outcomes[key].append(entry)
        print(key, *entry, flush=True)
    for key, data in outcomes.items():
        header = (*ID, *("s"+s for s in TESTS[key][0]), *TAIL[:-1], "meets_80", "meets_192")
        save(key, header, data, args.check)
