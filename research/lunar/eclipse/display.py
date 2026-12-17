"""Public interactive data for the 47-date comparison, derived from the locked records."""

import argparse
import csv
import json

from learn import HERE, STATS, extract, inputs, summaries

import numpy as np


def data():
    reader = json.loads((HERE / "rules.json").read_text())["search"]
    output = {}
    for day, kind, sites in inputs("test"):
        curves = {}
        for site, blocks in sites.items():
            paired = extract(blocks, reader["input"])
            curve = summaries(paired)[STATS.index(reader["stat"]), 0]
            curves[site] = [round(float(n), 6) if np.isfinite(n) else None for n in curve]
        output[day] = {"day": day, "kind": kind, "curves": curves, "ranks": {}}
    with (HERE / "test_ranks.csv").open() as source:
        for record in csv.DictReader(source):
            item = output[record["day"]]
            item["ranks"][record["method"]] = int(record["rank"])
            if record["method"] == "search":
                item["score"] = float(record["score"])
    with (HERE / "moons.csv").open() as source:
        for row in csv.DictReader(source):
            day = row["full_moon_ut"][:10]
            if day in output:
                output[day].update(maximum=row["maximum"], almanac=row["full_moon_ut"], scan={})
    with (HERE / "wide.csv").open() as source:
        for row in csv.DictReader(source):
            item = output[row["day"]]
            item["start"] = row["begin"]
            item["scan"][row["method"]] = {
                "rank": int(row["rank"]),
                "slot": int(row["slot"]),
                "scores": [],
            }
    with (HERE / "sweep.csv").open() as source:
        for row in csv.DictReader(source):
            curve = output[row["day"]]["scan"][row["method"]]["scores"]
            if int(row["slot"]) != len(curve):
                raise ValueError(row)
            curve.append(round(float(row["score"]), 6) if int(row["sites"]) >= 2 else None)
    return list(output.values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    buf = json.dumps(data(), separators=(",", ":"), allow_nan=False) + "\n"
    dest = HERE / "dates.json"
    if args.check:
        if buf != dest.read_text():
            raise ValueError("Check dates.json")
    else:
        dest.write_text(buf)
