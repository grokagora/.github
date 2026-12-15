"""Recompute source rankings and the locked comparison from the saved correlations."""

import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check():
    groups = defaultdict(dict)
    with (HERE.parents[1] / "events.csv").open(newline="") as stream:
        known = {r["event"]: "A"+r["cluster"] for r in csv.DictReader(stream)}
    with (HERE / "scores.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            event = r["event"]
            group = groups[r["anchor"]]
            if event in group or known[event] != r["source"] or event.startswith("1975-221"):
                raise ValueError(f"Bad reference {event}")
            group[event] = r
            if r["mean"]:
                mean = (float(r["early"]) + float(r["late"])) / 2
                if abs(float(r["lag"])) > 120 or abs(float(r["mean"]) - mean) > 1.1e-8:
                    raise ValueError(f"Bad correlation at {event}")
    if set(groups) != {"53355.5", "47040", "55740"} or any(len(g) != 178 for g in groups.values()):
        raise ValueError("Reference library changed")
    for anchor, group in groups.items():
        valid = [r for r in group.values() if r["mean"]]
        if anchor == "47040":
            if valid:
                raise ValueError("13:04 coverage changed")
            continue
        a7 = [r for r in valid if r["source"] == "A7"]
        other = [r for r in valid if r["source"] != "A7"]
        if len(other) < 20 or not any(r["source"] == "A1" for r in other):
            raise ValueError("Insufficient alternatives")
        best = max(float(r["mean"]) for r in other)
        wins = sum(float(r["mean"]) > best and min(float(r["early"]), float(r["late"])) > 0 for r in a7)
        if (len(a7), len(other), len({r["source"] for r in other}), wins) != (7, 147, 60, 7 if anchor == "53355.5" else 0):
            raise ValueError(f"Source ranking changed at {anchor}")
        print(f"{anchor} s: {wins} of {len(a7)} A7 records beat all {len(other)} alternatives, support={wins >= 2}")


if __name__ == "__main__":
    check()
