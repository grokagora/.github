"""Replay the published visit counts and controls without external packages."""

import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "traverse"))
from verify import MINUTE, SOLAR, match


def rows(name):
    with (HERE / name).open() as fp:
        return list(csv.DictReader(fp))


def scan(name, start, n, expected, missing):
    series = {k: [] for k in SOLAR.values()}
    for r in rows(f"traverse/{name}.csv"):
        if r["cell"]:
            series[r["cell"]].append((datetime.fromisoformat(r["utc"]), int(r["count"])))
    grid = {i: match(series, start+i*MINUTE) for i in range(n)}
    if [i for i in grid if grid[i]] != expected or sum(x is None for x in grid.values()) != missing:
        raise ValueError(f"{name} control windows disagree")
    return series


def visit(name, series, start, end, counts, code):
    samples = [(t, x) for cell in series.values() for t, x in cell if start <= t < end]
    summary = len(samples), sum(x < 2 for t, x in samples), min(x for t, x in samples if x >= 2)
    if summary != counts:
        raise ValueError(f"{name} brightness counts differ")
    detail = rows(f"traverse/{name}.csv")
    if len(detail) != 894 or len({r["receiver"] for r in detail}) != 1:
        raise ValueError(f"Incomplete {name}")
    for a, b in pairwise(detail):
        delta = datetime.fromisoformat(b["utc"])-datetime.fromisoformat(a["utc"])
        if (int(b["frame"])-int(a["frame"])) % 90 != 1 or delta not in (timedelta(milliseconds=603), timedelta(milliseconds=604)):
            raise ValueError(f"Timing mismatch at {b['utc']}")
    for r in detail:
        f = int(r["frame"])
        if 1 <= f <= 5 and r["mode"] != code[f-1]:
            raise ValueError(f"Wrong station at {r['utc']}")
        if f in SOLAR and (datetime.fromisoformat(r["utc"]), int(r["count"])) not in series[SOLAR[f]]:
            raise ValueError(f"Wrong cell value at {r['utc']}")
        if r["accepted_octal"] in ("027", "031"):
            raise ValueError("Detector power change")
    print(name, len(samples), "readings,", counts[1], "near dark")


def plate():
    data = defaultdict(list)
    for r in rows("traverse/thermistor.csv"):
        data[r["cycle"]].append((datetime.fromisoformat(r["utc"]), int(r["AX2"])))
    counts = []
    for summary in rows("traverse/cycles.csv"):
        values = data[summary["cycle"]]
        steps = [b-a for (s, a), (t, b) in pairwise(values) if 53 <= (t-s).total_seconds() <= 56]
        measured = len(steps), sum(d > 1 for d in steps), max(steps)
        if measured != tuple(int(summary[k]) for k in ("pairs", "up_gt1", "max_up")):
            raise ValueError("Thermistor steps changed")
        counts.append(measured)
    if counts != [(1584, 3, 7), (1590, 0, 1), (1565, 0, 1), (1580, 0, 1)]:
        raise ValueError("Plate comparison differs")
    print("Verified", sum(t[0] for t in counts[1:]), "later thermistor pairs")


def controls():
    ids = rows("identities.csv")
    if (len(ids), sum(int(r["checked"]) for r in ids), sum(int(r["successive_disagreements"]) for r in ids)) != (87, 134710, 1):
        raise ValueError("Station audit differs")
    duplicate = rows("overlap.csv")
    modes = "".join(r["mode"] for r in duplicate if 1 <= int(r["frame"]) <= 5)
    if len(duplicate) != 126 or modes != "10110"*2 or sum(int(r["other_bit_changes"]) for r in duplicate) != 1:
        raise ValueError("October comparison differs")
    april = {r["cell"]: int(r["shift_s"]) for r in rows("levels.csv")
             if r["date"] == "1977-04-04" and r["site"] == "15"}
    if april != {"AX4": 110, "AX5": 51}:
        raise ValueError("April prediction changed")
    scores = defaultdict(dict)
    for r in rows("model.csv"):
        if r["calibrated"] == "1":
            scores[r["date"], r["site"]][r["model"]] = float(r["rms_pp"])
    wins = [sum(v["memory"] < v[k] for v in scores.values()) for k in ("shift", "shift_power")]
    if len(scores) != 10 or wins != [10, 9]:
        raise ValueError("Model scores differ")
    print("Verified the October station mismatch and eclipse summaries")


if __name__ == "__main__":
    a = scan("station", datetime(1971, 2, 6, 8, 11), 275, [227, 228, 229, 230], 1)
    b = scan("hadley", datetime(1971, 8, 1, 12, 45), 322, [264, 265], 0)
    c = scan("ocean", datetime(1969, 11, 20, 3, 55), 230, [], 8)
    results = [match(a, datetime(1971, 2, 6, 12, 0, 14)), match(b, datetime(1971, 8, 1, 17, 9, 45)),
               match(b, datetime(1971, 8, 1, 17, 27, 30)), match(c, datetime(1969, 11, 20, 4, 22, 34))]
    if results != [True, True, False, False]:
        raise ValueError("Visit tests changed")
    visit("detail", a, datetime(1971, 2, 6, 8, 11, 15), datetime(1971, 2, 6, 12, 45, 56), (905, 9, 32), "10110")
    visit("hadley-detail", b, datetime(1971, 8, 1, 12, 45), datetime(1971, 8, 1, 18, 6), (1063, 2, 31), "10011")
    plate()
    controls()
