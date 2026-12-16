"""Reconcile station assignments with score margins, site totals and shifts."""

import csv
from collections import defaultdict
from math import isclose
from pathlib import Path

RULE = "centered_review_single"


def rows(name):
    with Path(__file__).with_name(name + ".csv").open() as stream:
        return list(csv.DictReader(stream))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify():
    by_station = defaultdict(int)
    for r in rows("provenance"):
        by_station[r["station"]] += int(r["rows"])
    require(by_station == {"AXBA1": 2358, "HYSB1": 258}, "original window totals")
    require(
        sum(int(r["rows"]) for r in rows("counter-provenance")) == 582, "extra picks"
    )
    require(not any(int(r["tied_outside"]) for r in rows("cuts")), "quota ties")
    margins = defaultdict(dict)
    for r in rows("margins"):
        margins[r["channel"], r["window"]][r["candidate"]] = float(r["lift"])
    require(len(margins) == 116, "paired sensor coverage")
    summary = defaultdict(list)
    totals = defaultdict(list)
    for r in rows("results"):
        group = (r["scope"], r["unit"], r["channel"], r["method"])
        totals[group].append(float(r["credit"]))
        summary[group, r["station"]].append(r)
        if r["scope"] != "available" or r["method"] != RULE or r["unit"] != "window":
            continue
        scores = margins.pop((r["channel"], r["id"]))
        top = sorted(
            k for k, v in scores.items() if abs(v - max(scores.values())) < 1e-8
        )
        credit = (r["station"] in top) / len(top)
        require(
            "|".join(top) == r["winner"] and isclose(credit, float(r["credit"])),
            r["id"],
        )
    require(not margins, "missing primary comparisons")
    for e in rows("summary"):
        group = (e["scope"], e["unit"], e["channel"], e["method"])
        data = summary.pop((group, e["station"]))
        require(len(data) == int(e["units"]), group)
        for out, field in (("right", "credit"), ("raw", "raw"), ("mean_rank", "rank")):
            total = sum(float(r[field]) for r in data)
            value = total / len(data) if out == "mean_rank" else total
            require(isclose(value, float(e[out]), abs_tol=1e-8), group)
    require(not summary and len(totals) == 288, "methods")
    for scope, unit, n, primary, energy in (
        ("available", "window", 58, (52, 52.5), (58, 25)),
        ("available", "date", 19, (19, 19), (19, 7)),
        ("complete", "window", 39, (34, 35), (39, 14)),
        ("complete", "date", 14, (14, 14), (14, 4)),
    ):
        for channel, a, b in zip(("HDH", "HHZ"), primary, energy, strict=True):
            for method, expected in ((RULE, a), ("band_rank", b)):
                data = totals[scope, unit, channel, method]
                require(len(data) == n and sum(data) == expected, method)
    offsets = rows("shifts")
    require(
        [int(r["offset"]) for r in offsets] == list(range(708)), "rotation coverage"
    )
    for group, actual, best in (
        ("available_HDH", 52, 39),
        ("available_HHZ", 52.5, 47),
        ("complete_HDH", 34, 26),
        ("complete_HHZ", 35, 31),
    ):
        scores = [float(r[group]) for r in offsets]
        require(scores[0] == actual and max(scores[1:]) == best, group)
    print(
        "Verified 58 paired windows, 19 dates, 36 scores and 708 timestamp rotations."
    )


if __name__ == "__main__":
    verify()
