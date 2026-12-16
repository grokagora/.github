"""Recalculate the reported comparisons from the public aggregate tables."""

import csv
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUDGETS = (5, 10, 20)
METHODS = ("current", "history", "symmetric", "relative")
CUTOFFS = (0, 50, 100)


def table(name, keys, size):
    rows = {}
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as source:
        for record in csv.DictReader(source):
            row = {k: int(v) if v.removeprefix("-").isdigit() else v for k, v in record.items()}
            key = tuple(row[k] for k in keys.split())
            if key in rows:
                raise ValueError(f"{name} has a duplicate key {key}")
            rows[key] = row
    if len(rows) != size:
        raise ValueError(f"{name} has {len(rows)} rows, expected {size}")
    return rows


def totals(rows, fields):
    return tuple(sum(row[field] for row in rows) for field in fields.split())


def values(row, fields):
    return tuple(row[field] for field in fields.split())


def check_curve(curve, limit):
    assert len(curve) == 101 and limit >= curve[0] and curve[-1] >= 0
    assert curve == sorted(curve, reverse=True)


def check_subtotals(rows, fields):
    # ALL occurs on each axis. Sum only the cells with both identifiers present.
    cells = [(s, label) for s, label in rows if "ALL" not in (s, label)]
    assert len(cells) == 41
    for (site, label), row in rows.items():
        assert 0 <= row["full"] <= row["half"] <= row["any_hit"] <= row["eligible"]
        if "ALL" in (site, label):
            parts = [rows[s, t] for s, t in cells if site in (s, "ALL") and label in (t, "ALL")]
            assert values(row, fields) == totals(parts, fields), (site, label)


def check_uncertainty(coverage, sites):
    estimates = table("uncertainty", "method metric", 9)
    for (method, metric), row in estimates.items():
        field = "any_hit" if metric == "any" else metric
        delta = [
            coverage[10, method, s, "ALL"][field] - coverage[10, "current", s, "ALL"][field] for s in sites
        ]
        change = sum(delta)
        assert row["difference"] == change
        assert row["site_wins"] == sum(d > 0 for d in delta)
        assert row["site_losses"] == sum(d < 0 for d in delta)
        assert row["min_without_one"] == change - max(delta)
        assert row["max_without_one"] == change - min(delta)
        assert float(row["percent_points"]) == round(100 * change / 67018, 3)
        assert float(row["low"]) <= float(row["percent_points"]) <= float(row["high"])


def antarctic(phase, common):
    prefix = "offset-" if phase else ""
    clips = table(prefix + "sites", "budget method site", 84)
    sites = {s for _, _, s in clips}
    assert len(sites) == 7
    coverage = table(prefix + "annotation-coverage", "budget method site label", 672)
    extent = table(prefix + "annotation-extent", "budget method subset percent", 2424)
    crossings = []
    for budget in BUDGETS:
        curves = {}
        for method in METHODS:
            grouped = {(s, t): row for (b, m, s, t), row in coverage.items() if (b, m) == (budget, method)}
            fields = "eligible any_hit half full"
            check_subtotals(
                grouped,
                fields
                + " whole whole_hit unique_rows unique_hit onset_hit eligible_us heard_us gained lost",
            )
            shared = {
                (s, t): row
                for (p, b, m, s, t), row in common.items()
                if (p, b, m) == (phase, budget, method)
            }
            check_subtotals(shared, fields)
            assert shared["ALL", "ALL"]["eligible"] == 65539
            for (s, t), row in grouped.items():
                base = coverage[budget, "current", s, t]
                assert row["eligible"] == base["eligible"]
                assert row["any_hit"] == base["any_hit"] + row["gained"] - row["lost"]
                assert shared[s, t]["eligible"] <= row["whole"]
            for site in sites:
                row = clips[budget, method, site]
                same = "n positive selected first"
                assert values(row, same) == values(clips[budget, "current", site], same)
                assert row["first_kept"] <= row["any_in_run"] <= row["first"]
                assert row["any_in_run"] <= row["retained"] <= min(row["positive"], row["selected"])
            summary = grouped["ALL", "ALL"]
            for subset, denominator in (("all", "eligible"), ("untruncated", "whole")):
                sequence = [extent[budget, method, subset, p] for p in range(101)]
                assert all(r["eligible"] == summary[denominator] for r in sequence)
                counts = [r["covered"] for r in sequence]
                check_curve(counts, summary[denominator])
                if subset == "all":
                    curves[method] = counts
                    assert tuple(counts[i] for i in CUTOFFS) == values(summary, "any_hit half full")
                else:
                    assert counts[0] == summary["whole_hit"]
                    assert all(a <= b for a, b in zip(counts, curves[method]))
        diff = [a - b for a, b in zip(curves["symmetric"], curves["current"])]
        crossings.append(next(i for i, d in enumerate(diff) if d > 0))
        assert diff[0] < 0 < diff[-1]
        if budget == 10:
            queues = [clips[10, "current", s] for s in sites]
            counts = totals(queues, "n selected") + (coverage[10, "current", "ALL", "ALL"]["eligible"],)
            assert counts == ((1266978, 126752, 66528) if phase else (1273277, 127382, 67018))
            retained = tuple(
                sum(clips[10, method, site]["retained"] for site in sites)
                for method in ("current", "symmetric")
            )
            assert retained == ((37878, 42564) if phase else (38313, 43190))
            print(f"Marked clips retained at 10% review {retained[0]:,} to {retained[1]:,}")
            assert (diff[0], diff[50], diff[-1]) == (
                (-3524, -1971, 5121) if phase else (-3650, -2084, 5359)
            )
            print(
                f"Grid {phase / 1e6:g}s, {counts[1]:,} slots. Three-clip change at any, half and full overlap",
                diff[0],
                diff[50],
                diff[-1],
            )
    assert crossings == ([62, 62, 58] if phase else [62, 61, 58])
    print("First integer percentages favoring three clips at 5%, 10% and 20% review", crossings)
    if not phase:
        check_uncertainty(coverage, sites)


def compare_classifiers(trees, sources):
    linear = table("pacific-linear", "seed method budget recording", 180)
    fields = "annotations selected any half complete"
    primary = []
    full = []
    by_file = {budget: [] for budget in BUDGETS}
    for seed, budget in product(range(20261215, 20261220), BUDGETS):
        for method in ("current", "relative"):
            parts = []
            for (file,), source in sources.items():
                key = seed, method, budget, file
                row = linear[key]
                notes = source["notes"] + source["additional"]
                slots = ((source["bins"] - 12) * budget + 99) // 100
                assert values(row, "annotations selected") == (notes, slots)
                assert values(trees[key], "annotations selected") == (notes, slots)
                assert 0 <= row["complete"] <= row["half"] <= row["any"] <= row["annotations"]
                parts.append(row)
            assert values(linear[seed, method, budget, "ALL"], fields) == totals(parts, fields)
        for (file,) in sources:
            local = linear[seed, "relative", budget, file]
            base = linear[seed, "current", budget, file]
            by_file[budget].append(local["any"] - base["any"])

        base = linear[seed, "current", budget, "ALL"]
        local = linear[seed, "relative", budget, "ALL"]
        tree_base = trees[seed, "current", budget, "ALL"]
        tree_local = trees[seed, "relative", budget, "ALL"]
        assert base["annotations"] == 2947
        assert base["selected"] == {5: 16774, 10: 33545, 20: 67090}[budget]
        for field in ("any", "half"):
            assert local[field] < base[field] and tree_local[field] > tree_base[field]
        full.append(local["complete"] - base["complete"])
        if budget == 10:
            primary.append(
                (
                    tree_local["any"] - tree_base["any"],
                    local["any"] - base["any"],
                    local["complete"] - base["complete"],
                    base["any"] - tree_base["any"],
                    tree_local["any"] - local["any"],
                )
            )

    def outcomes(changes):
        return sum(d > 0 for d in changes), changes.count(0), sum(d < 0 for d in changes)

    tree, logistic, complete, clip_lead, local_lead = zip(*primary)
    assert tree == (345, 467, 288, 349, 280)
    assert logistic == (-146, -88, -98, -121, -110)
    assert (min(clip_lead), max(clip_lead)) == (30, 136)
    assert (min(local_lead), max(local_lead)) == (299, 440)
    assert outcomes(complete) == (2, 1, 2)
    assert outcomes(full) == (6, 2, 7)
    assert outcomes(by_file[10]) == (4, 1, 20)
    assert outcomes([d for changes in by_file.values() for d in changes]) == (15, 2, 58)
    print("California at 10% review, pooled changes in marks reached by training seed")
    print("Boosted trees", *tree)
    print("Logistic regression", *logistic)


def california():
    sources = table("pacific-source", "recording", 5)
    files = [key[0] for key in sources]
    queues = table("pacific", "scope mode method budget recording", 240)
    coverage = table("pacific-coverage", "mode method budget labels recording cutoff", 5568)
    controls = table("pacific-seed-controls", "seed method budget recording", 360)
    assert totals(sources.values(), "bins notes additional") == (335500, 2765, 182)
    for mode, method, budget in product(("refit", "transfer"), METHODS, BUDGETS):
        for scope, file in product(("archive", "sections"), files):
            row = queues[scope, mode, method, budget, file]
            base = queues[scope, "transfer", "current", budget, file]
            fields = "n marked first selected"
            assert values(row, fields) == values(base, fields)
            assert row["selected"] == (row["n"] * budget + 99) // 100
            assert row["first_kept"] <= row["any_in_run"] <= row["first"]
            assert row["any_in_run"] <= row["retained"] <= min(row["marked"], row["selected"])
        for labels in ("all", "raven"):
            key = mode, method, budget, labels
            curve = [coverage[key + ("ALL", i)] for i in range(101)]
            check_curve([r["retained"] for r in curve], curve[0]["notes"])
            assert all(values(r, "notes selected") == values(curve[0], "notes selected") for r in curve)
            for i in CUTOFFS:
                parts = [coverage[key + (file, i)] for file in files]
                fields = "notes selected retained"
                assert totals(parts, fields) == values(curve[i], fields)
                for file, part in zip(files, parts):
                    src = sources[file,]
                    assert part["notes"] == src["notes"] + (src["additional"] if labels == "all" else 0)
                    assert part["selected"] == queues["archive", mode, method, budget, file]["selected"]
    metrics = "any half complete"
    wins = 0
    for seed, budget in product(range(20261215, 20261220), BUDGETS):
        for method in ("current", "distant", "median", "relative"):
            parts = [controls[seed, method, budget, f] for f in files]
            row = controls[seed, method, budget, "ALL"]
            fields = "annotations selected " + metrics
            assert totals(parts, fields) == values(row, fields)
            for file, part in zip(files, parts):
                endpoint = coverage["transfer", "current", budget, "all", file, 0]
                assert values(part, "annotations selected") == values(endpoint, "notes selected")
                assert 0 <= part["complete"] <= part["half"] <= part["any"] <= part["annotations"]
                if seed == 20261215 and method in ("relative", "current"):
                    assert values(part, metrics) == tuple(
                        coverage["transfer", method, budget, "all", file, p]["retained"] for p in CUTOFFS
                    )
        for file in files:
            local = controls[seed, "relative", budget, file]
            base = controls[seed, "current", budget, file]
            wins += all(local[m] > base[m] for m in metrics.split())
    assert wins == 75
    observed = [
        values(controls[20261215, m, 10, "ALL"], metrics)
        for m in ("current", "relative", "distant", "median")
    ]
    assert observed == [(1084, 995, 548), (1429, 1340, 747), (1172, 1082, 606), (908, 844, 491)]
    print("California transfer at 10% review, clip alone and local difference", *observed[:2])
    print(
        f"Boosted trees with the local difference improved all three counts in {wins}/75 file comparisons"
    )
    compare_classifiers(controls, sources)
    for scope, expected in (("archive", (27, 35)), ("sections", (14, 12))):
        runs = tuple(
            sum(queues[scope, "transfer", m, 10, f]["any_in_run"] for f in files)
            for m in ("current", "relative")
        )
        assert runs == expected
        print(f"California {scope}, runs reached", *runs)


def cape():
    stamps = table("cape/timestamps", "day", 17)
    assert totals(stamps.values(), "rows") == (101468,)
    assert [day for (day,) in stamps if stamps[day,]["seconds"] != 60] == [20080408]
    assert values(stamps[20080408,], "rows seconds") == (7279, 1)
    daily = table("cape/daily", "date policy ranker", 176)
    summary = table("cape/summary", "test_year policy ranker", 22)
    dates = {date for date, _, _ in daily}
    assert {int(d.replace("-", "")) for d in dates} == {day for (day,) in stamps} - {20080408}
    fields = "eligible positives targets kept confirmed recovered false_positives"
    for (year, policy, ranker), row in summary.items():
        parts = [daily[d, policy, ranker] for d in dates if d.startswith(str(year))]
        assert len(parts) == 8 and totals(parts, fields) == values(row, fields)
        assert abs(float(row["recall"]) - row["confirmed"] / row["positives"]) < 1e-12
        for part in parts:
            raw = daily[part["date"], "frozen", "raw"]
            assert part["kept"] == part["confirmed"] + part["false_positives"]
            assert part["recovered"] <= part["targets"] <= part["positives"]
            assert part["test_year"] == year and part["cutoff"] == row["cutoff"]
            if policy == "matched":
                assert part["kept"] == raw["kept"]
    for year, expected in ((2009, (39180, 2199, 194, 487, 247)), (2008, (40055, 1984, 42, 106, 96))):
        current, history, priority = [
            summary[year, "matched", m] for m in ("current", "history", "priority")
        ]
        misses = tuple(r["targets"] - r["recovered"] for r in (current, history, priority))
        assert values(current, "kept targets") + misses == expected
        change = history["confirmed"] - current["confirmed"]
        assert change == (139 if year == 2009 else 323)
        losses = sum(
            daily[d, "matched", "history"]["recovered"] < daily[d, "matched", "current"]["recovered"]
            for d in dates
            if d.startswith(str(year))
        )
        assert losses == (8 if year == 2009 else 7)
        print(
            f"Cape Cod Bay {year}, {change:+} confirmed rows. First timestamps missed with current, history and priority",
            *misses,
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable consistency checks.")
    common = table("offset-common-intervals", "phase_us budget method site label", 1344)
    for phase in (0, 2500000):
        antarctic(phase, common)
    california()
    cape()
