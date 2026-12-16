"""Recalculate the pulse comparisons offline from published aggregate tables."""

import csv
import hashlib
import json
import re
from datetime import datetime, timedelta
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUDGETS = (5, 10, 20)
DAYS = tuple(f"2022-12-{day:02}" for day in (1, 3, 5, 7, 8, 10, 15))
SHIFTS = ("shift_-5s", "shift_-1s", "shift_+1s", "shift_+5s")
PULSE = ("down", "up", "single", "energy", "local", "flanks")
REVERSE = ("reverse", "power", "phase1", "phase2", "phase3")
FITTED = ("trees_current", "trees_relative", "logistic_current", "logistic_relative")
METHODS = PULSE + REVERSE + FITTED
EARLIER = ("california", "casey_A", "casey_B", "stellwagen")
COUNTS = ("annotations", "selected", "any", "half", "complete")
PAIRED = ("both", "forward_only", "method_only", "shared_clips")


def table(name, keys, expected):
    rows = {}
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        for record in csv.DictReader(stream):
            row = {k: int(v) if v.isdigit() else v for k, v in record.items()}
            key = tuple(row[k] for k in keys.split())
            assert key not in rows, (name, key)
            rows[key] = row
    assert rows.keys() == set(expected), name
    return rows


def sources():
    chunks = json.loads((ROOT / "sources.json").read_text())
    assert len(chunks) == len({row["sha256"] for row in chunks}) == 28
    prefix = "https://service.earthscope.org/fdsnws/dataselect/1/query?network=4U&station=SJO03&channel=CDH&location=--"
    for chunk, (day, hour) in zip(chunks, product(DAYS, range(0, 24, 6))):
        start = datetime.fromisoformat(day) + timedelta(hours=hour)
        stop = start + timedelta(hours=6)
        assert chunk["file"] == start.strftime("%Y%m%dT%H.mseed")
        assert chunk["url"] == f"{prefix}&starttime={start.isoformat()}&endtime={stop.isoformat()}"
        assert chunk["bytes"] > 0 and re.fullmatch("[0-9a-f]{64}", chunk["sha256"])
    # The offline check pins the published manifest. replay.py rebuilds the two primary rankings.
    manifest = ROOT / "azores-seals.csv"
    assert (
        hashlib.sha256(manifest.read_bytes()).hexdigest()
        == "6d665c434e06a74b076105e7cdafa45022c164133c6e078e8e8ae312b4390ce2"
    )
    masks = table("azores-seals", "method budget", product(METHODS, BUDGETS))
    assert len({r["queue_sha256"] for r in masks.values()}) == 45
    for (_, budget), row in masks.items():
        assert row["site"] == "azores" and re.fullmatch("[0-9a-f]{64}", row["queue_sha256"])
        assert row["selected"] == 168 * ((708 * budget + 99) // 100)
    return masks


def bounds():
    oracle = table("fin-oracle", "archive budget", product((*EARLIER, "azores"), BUDGETS))
    for (archive, budget), row in oracle.items():
        assert 0 < row["marked_blocks"] <= row["blocks"]
        assert row["selected"] < row["eligible"]
        assert 0 < row["maximum"] == row["upper"] <= row["simple_bound"] <= row["annotations"]
        assert row["overcount"] == row["simple_bound"] - row["maximum"]
        assert 0 <= row["tighter_blocks"] <= min(row["overcount"], row["marked_blocks"])
        assert abs(float(row["fraction"]) - row["maximum"] / row["annotations"]) <= 5.1e-13
        assert all(
            row[field] == oracle[archive, 5][field]
            for field in ("eligible", "annotations", "blocks", "marked_blocks")
        )
        if archive in ("azores", "stellwagen"):
            assert row["eligible"] == 168 * 708 and row["blocks"] == 168
            assert row["selected"] == 168 * ((708 * budget + 99) // 100)
    assert [oracle[s, 10]["maximum"] for s in EARLIER] == [2947, 288, 1574, 16041]
    assert [oracle["azores", b]["maximum"] for b in BUDGETS] == [2729, 4869, 8639]
    bound = oracle["azores", 10]
    assert (bound["marked_blocks"], bound["simple_bound"], bound["overcount"]) == (78, 4895, 26)
    print(f"Azores upper bound at 10% is {bound['maximum']:,} of {bound['annotations']:,} marks")
    return oracle


def coverage(row, limit):
    assert row["selected"] == limit["selected"] and row["annotations"] == limit["annotations"]
    assert 0 <= row["complete"] <= row["half"] <= row["any"] <= limit["maximum"]


def paired(row, forward):
    assert row["any"] == row["both"] + row["method_only"]
    assert forward["any"] == row["both"] + row["forward_only"]
    assert row["both"] + row["method_only"] + row["forward_only"] <= row["annotations"]
    assert all(row[k] >= 0 for k in PAIRED)
    assert row["shared_clips"] <= row["selected"]
    if row["method"] == "down":
        assert row["both"] == row["any"] and row["shared_clips"] == row["selected"]


def controls(oracle):
    ratios = {(30, 15, 225): 9.286095984, (28, 16, 120): 5.905104041, (24, 15, 90): 4.224677363}
    trials = table("synthetic", "start_hz end_hz samples", ratios)
    for template, row in trials.items():
        assert row["forward_wins"] == row["clips"] == 600
        assert float(row["median_ratio"]) == ratios[template]
    pulse = table("pulse", "archive method budget", product(EARLIER, PULSE, BUDGETS))
    reverse = table(
        "reversal", "archive method budget", product(EARLIER, ("down", *REVERSE), BUDGETS)
    )
    for (site, _, budget), row in pulse.items():
        coverage(row, oracle[site, budget])
    for (site, method, budget), row in reverse.items():
        coverage(row, oracle[site, budget])
        forward = pulse[site, "down", budget]
        paired(row, forward)
        if method == "down":
            assert all(row[field] == forward[field] for field in COUNTS)
        if site == "casey_B":
            assert row["shared_clips"] == reverse["casey_A", method, budget]["shared_clips"]
    assert pulse["casey_A", "energy", 10]["any"] == pulse["casey_A", "down", 10]["any"] == 259
    assert pulse["stellwagen", "flanks", 10]["any"] == 11798
    for site, (a, b, c) in zip(
        EARLIER, [(2707, 2687, 2608), (259, 228, 176), (846, 621, 425), (11513, 10824, 7492)]
    ):
        forward, backward = (reverse[site, m, 10] for m in ("down", "reverse"))
        assert (forward["any"], backward["any"], backward["both"]) == (a, b, c)
        assert pulse[site, "up", 10]["any"] < a
        print(f"{site} at 10% reached {a:,} forward, {b:,} backward, {c:,} common")
    print("Synthetic falling sweeps preferred forward in all 1,800 paired trials")


def azores(oracle, masks):
    labels = ("azores", *DAYS, *SHIFTS)
    rows = table("azores", "archive method budget", product(labels, METHODS, BUDGETS))
    for (label, method, budget), row in rows.items():
        forward = rows[label, "down", budget]
        paired(row, forward)
        assert row["random_expected"] == forward["random_expected"]
        assert 0 < float(row["random_expected"]) < row["annotations"]
        total = rows["azores", method, budget]
        slots = masks[method, budget]["selected"]
        assert row["selected"] * (7 if label in DAYS else 1) == slots
        if label == "azores":
            coverage(row, oracle[label, budget])
            daily = [rows[day, method, budget] for day in DAYS]
            for field in COUNTS + PAIRED:
                assert sum(r[field] for r in daily) == row[field], (method, budget, field)
            assert (
                abs(sum(float(r["random_expected"]) for r in daily) - float(row["random_expected"]))
                < 4e-9
            )
        else:
            assert row["annotations"] == forward["annotations"]
            assert 0 <= row["complete"] <= row["half"] <= row["any"] <= row["annotations"]
            if label in SHIFTS:
                assert row["shared_clips"] == total["shared_clips"]
        if budget != 5:
            previous = rows[label, method, budget // 2]
            assert previous["annotations"] == row["annotations"]
            assert all(
                row[k] >= previous[k] for k in ("both", "shared_clips", "any", "half", "complete")
            )
    return rows


def primary(rows):
    # Counts of marks spanning one, two or three eligible clips from the source replay.
    spans = (1326, 9219, 945)
    for budget, expected in zip(BUDGETS, [(96.7, 49.3), (97.0, 62.7), (98.2, 79.4)]):
        forward, backward = (rows["azores", m, budget] for m in ("down", "reverse"))
        assert sum(spans) == forward["annotations"] == 11490
        k = forward["selected"] // 168
        random = sum(
            count * (1 - Fraction(comb(708 - k, width), comb(708, width)))
            for width, count in enumerate(spans, 1)
        )
        assert abs(float(forward["random_expected"]) - float(random)) < 5.1e-10
        a, b, c = forward["any"], backward["any"], backward["both"]
        ratio, same = round(100 * b / a, 1), round(100 * c / a, 1)
        assert (ratio, same) == expected and a > random and 10 * b >= 9 * a
        assert backward["half"] < forward["half"] and backward["complete"] > forward["complete"]
        ranking = sorted(METHODS, key=lambda m: rows["azores", m, budget]["any"], reverse=True)
        assert ranking[:2] == ["flanks", "down"] and set(ranking[-4:]) == set(FITTED)
        print(
            f"Azores {budget}% reached {a:,} forward, {b:,} backward ({ratio:.1f}% as many), {c:,} shared ({same:.1f}% of forward)"
        )
    reverse = rows["azores", "reverse", 10]
    assert tuple(reverse[k] for k in PAIRED) == (2523, 1501, 1379, 5552)
    assert reverse["selected"] == 11928
    for methods, expected in (
        (PULSE, [4024, 3896, 3891, 3761, 3767, 4098]),
        (REVERSE, [3902, 3659, 3901, 3933, 3891]),
        (FITTED, [3005, 3164, 2917, 3136]),
    ):
        assert [rows["azores", m, 10]["any"] for m in methods] == expected
    print(
        f"At 10%, {reverse['forward_only']:,} forward only and {reverse['method_only']:,} backward only. "
        f"Shared clips {reverse['shared_clips']:,} of {reverse['selected']:,}"
    )


def sensitivity(rows):
    total = rows["azores", "down", 10]["any"]
    flipped = rows["azores", "reverse", 10]["any"]
    below = []
    omitted = []
    for day in DAYS:
        forward, backward = (rows[day, m, 10] for m in ("down", "reverse"))
        a, b = forward["any"], backward["any"]
        assert min(a, b) > float(forward["random_expected"])
        if 10 * b < 9 * a:
            below.append((day, a, b))
        omitted.append(100 * (flipped - b) / (total - a))
    assert below == [("2022-12-10", 72, 47)]
    assert (round(min(omitted), 1), round(max(omitted), 1)) == (96.6, 97.5)
    shifts = [tuple(rows[label, m, 10]["any"] for m in ("down", "reverse")) for label in SHIFTS]
    assert shifts == [(2675, 2469), (4014, 3886), (4012, 3891), (2072, 2198)]
    print(
        f"Six of seven dates met the 90% ratio. Omitting one date gave {min(omitted):.1f}% to {max(omitted):.1f}%"
    )
    print("Shifted marks at 10% (forward, backward) for -5, -1, +1 and +5 seconds", *shifts)


def paired_extent(rows):
    criteria = ("any", "half", "center", "complete")
    paired = table("azores-extent", "budget criterion", product(BUDGETS, criteria))
    for (pct, label), row in paired.items():
        assert row["both"] + row["lost"] == row["forward"]
        assert row["both"] + row["gained"] == row["reverse"]
        if label != "center":
            for column, method in (("forward", "down"), ("reverse", "reverse")):
                assert row[column] == rows["azores", method, pct][label]
        if label == "any":
            assert row["both"] == rows["azores", "reverse", pct]["both"]
    assert [paired[10, key]["both"] for key in criteria] == [2523, 2096, 2099, 307]
    assert [paired[10, "center"][key] for key in ("forward", "reverse")] == [3425, 3345]


def transfer():
    families = ("trees", "logistic")
    inputs = ("current", "relative")
    allocation = ("file", "uniform", "month")
    pairs = table(
        "casey-matched",
        "family method policy budget observer cohort",
        product(families, inputs, allocation, BUDGETS, "AB", ("all", "shared", "matched", "one")),
    )
    opposite = stable = 0
    for family, method, policy in product(families, inputs, allocation):
        a, b = [pairs[family, method, policy, 10, observer, "matched"] for observer in "AB"]
        assert a["annotations"] == b["annotations"] == 516
        if float(a["days_hit"]) < float(a["random_days"]) and float(b["days_hit"]) > float(
            b["random_days"]
        ):
            opposite += 1
            stable += float(a["omit_high"]) < 0 < float(b["omit_low"])
    assert (opposite, stable) == (6, 2)
    settings = (inputs, ("hour", "day"), BUDGETS, ("detected", "inclusive"), ("exclude", "extend"))
    scores = table(
        "stellwagen", "family method policy budget scope zero", product(families, *settings)
    )
    omissions = table(
        "stellwagen-omissions",
        "method policy budget scope zero metric",
        product(*settings, ("pooled", "equal_hours", "equal_days")),
    )
    key = ("relative", "hour", 10, "detected", "exclude")
    for family, count, mean in (("logistic", 7155, 17.19), ("trees", 6542, 15.76)):
        row = scores[(family, *key)]
        assert row["annotations"] == 42546 and row["reached"] == count
        assert round(100 * float(row["equal_hours"]), 2) == mean
    for metric in ("pooled", "equal_hours"):
        assert omissions[(*key, metric)]["logistic_leads"] == 7


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable consistency checks.")
    oracle = bounds()
    controls(oracle)
    data = azores(oracle, sources())
    primary(data)
    sensitivity(data)
    paired_extent(data)
    transfer()
