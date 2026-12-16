"""Exploratory long-period station ranks for every strict joint match."""

import argparse

from review import select, station_day
from scan_gap import HERE, records, save, signal_a7, stacks
from followup import TESTS, evaluate, station_curve, valid
from train import rows

HEADER = (
    "day",
    "anchor_s",
    "family",
    "kind",
    "station",
    "correlation",
    "shifts",
    "at_least_as_high",
    "tail",
)


def ranks():
    targets = list(select())
    for kind, (stations, channels, intervals) in TESTS.items():
        templates, _ = stacks(stations, channels, intervals)
        joint = {(r["day"], r["anchor_s"]): r for r in rows(HERE / f"{kind}.csv")}
        for row in targets:
            day, anchor, family = row["day"], row["anchor_s"], row["family"]
            signal_a7.trace = station_day(day)
            for site, data in zip(stations, records(day, stations), strict=True):
                curve = station_curve(data, valid(data), site, family, intervals, templates)
                # Reuse the joint test with only this station's valid shifts.
                score, shifts, high, tail = evaluate(row, curve[None, :])[-5:-1]
                if score != joint[day, anchor]["s" + site]:
                    raise ValueError(f"{day} {anchor} {kind} S{site} score changed")
                yield day, anchor, family, kind, site, score, shifts, high, tail


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("individual", HEADER, list(ranks()), args.check)
