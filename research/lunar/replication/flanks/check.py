"""Audit interval scores, timing comparisons and sensor omissions offline."""

import csv
from collections import defaultdict
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def require(test, label):
    if not test:
        raise ValueError(f"Check failed for {label}")


def decisions(name):
    groups = defaultdict(dict)
    for r in read(name):
        key = (r["day"], r["kind"], r["anchor_s"])
        phase = r["interval"]
        require(phase not in groups[key], key)
        groups[key][phase] = None
        if not r["score"] or int(r["shifts"]) < 10000:
            require(not r["signal"], key)
            continue
        scores = [float(r[s]) for s in ("s12", "s15", "s16") if r[s]]
        require(len(scores) == (3 if phase == "trailing" else 2), key)
        require(abs(sum(scores)/sqrt(len(scores))-float(r["score"])) < 2e-7, key)
        tail = (1+int(r["at_least"]))/(1+int(r["shifts"]))
        require(abs(tail-float(r["tail"])) < 1e-9, key)
        hit = tail <= 0.01 and sum(x > 0 for x in scores) >= 2
        require(int(r["signal"]) == int(hit), key)
        groups[key][phase] = tail > 0.01 if phase == "before" else hit
    tally = {True: [0,0,0], False: [0,0,0]}
    for key, tests in groups.items():
        require(set(tests) == {"before","leading","trailing"}, key)
        counts = tally[key[1] == "unlisted"]
        counts[0] += 1
        counts[1] += None not in tests.values()
        counts[2] += all(tests.values())
    return groups, tally


def check():
    aug, first = decisions("scores")
    nov, second = decisions("neighbors")
    require(first == {True:[75,65,0], False:[8,4,4]}, first)
    require(second == {True:[104,87,0], False:[3,3,2]}, second)
    for data, day, anchor in ((aug, "1975-221", "53355.500"), (nov, "1975-305", "646.250")):
        require(data[day, "unlisted", anchor] == {"before":True, "leading":False, "trailing":True}, day)
    masks = read("components")
    require(len(masks) == 6, "number of channel masks")
    for row in masks:
        require(row["three_stations"] == "1", "Apollo 12 sensitivity")
        require(int(row["four_stations"]) == int(row["omit14"] != "mh2"), "Apollo 14 sensitivity")
    axes = {r["day"]:r for r in read("axes")}
    for day in ("1975-221", "1975-249"):
        for section in ("early", "late"):
            require(abs(float(axes[day][section + "_mh1"])) < 0.05, day)
            require(float(axes[day][section + "_mh2"]) > 0.3, day)
    print("Verified 179 candidate alignments, 11 controls and six sensor combinations")


if __name__ == "__main__":
    check()
