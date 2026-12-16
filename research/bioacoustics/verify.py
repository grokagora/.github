"""Recalculate the reported comparisons from the public aggregate tables."""

import csv
import subprocess
import sys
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


def compare_classifiers(trees, linear, sources):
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


def review_windows(sources, trees, linear):
    rows = table("pacific-windows", "seed family method policy budget recording", 2160)
    families = {"trees": trees, "logistic": linear}
    policies = ("file", "uniform", "shifted", "short", "hour", "swapped")
    methods = ("current", "relative")
    metrics = "any half complete"
    fields = "annotations selected " + metrics
    seeds = range(20261215, 20261220)

    files = [name for (name,) in sources]
    for seed, family, method, policy in product(seeds, families, methods, policies):
        previous = {}
        for budget in BUDGETS:
            key = seed, family, method, policy, budget
            for file in (*files, "ALL"):
                row = rows[key + (file,)]
                original = families[family][seed, method, budget, file]
                same = fields if policy == "file" else "annotations selected"
                assert values(row, same) == values(original, same)
                assert 0 <= row["complete"] <= row["half"] <= row["any"] <= row["annotations"]
                counts = values(row, metrics)
                if file in previous:
                    assert all(a <= b for a, b in zip(previous[file], counts))
                previous[file] = counts
            parts = [rows[key + file] for file in sources]
            assert values(rows[key + ("ALL",)], fields) == totals(parts, fields)

    for family in families:
        window_effects(rows, family, files)


def window_effects(rows, family, files):
    methods = ("current", "relative")
    seeds = range(20261215, 20261220)

    def count(seed, method, policy, budget=10, file="ALL", metric="any"):
        return rows[seed, family, method, policy, budget, file][metric]

    def changes(policy, budget=10, metric="any"):
        return [
            count(seed, "relative", policy, budget, metric=metric)
            - count(seed, "current", policy, budget, metric=metric)
            for seed in seeds
        ]

    def span(numbers):
        return min(numbers), max(numbers)

    is_tree = family == "trees"
    current = [count(seed, "current", "uniform") for seed in seeds]
    local = [count(seed, "relative", "uniform") for seed in seeds]
    assert current == ([1030, 1039, 1056, 1058, 988] if is_tree else [1010, 1005, 1024, 1017, 984])
    assert local == ([1134, 1166, 1152, 1152, 1112] if is_tree else [1042, 1048, 1076, 1058, 1018])
    intervals = [span(changes(p)) for p in ("short", "shifted", "hour")]
    assert intervals == (
        [(63, 107), (90, 131), (113, 168)] if is_tree else [(38, 51), (22, 47), (16, 44)]
    )
    assert changes("uniform") == ([104, 127, 96, 94, 124] if is_tree else [32, 43, 52, 41, 34])
    assert span(changes("uniform", 5)) == ((56, 75) if is_tree else (33, 52))
    assert span(changes("uniform", 20)) == ((142, 229) if is_tree else (-9, 44))
    losses = [span([count(s, m, "uniform") - count(s, m, "file") for s in seeds]) for m in methods]
    assert losses == ([(-112, 2), (-367, -187)] if is_tree else [(-183, -126), (-37, 18)])
    exceptions = []
    for seed, file in product(seeds, files):
        base = count(seed, "current", "uniform", file=file)
        diff = count(seed, "relative", "uniform", file=file) - base
        if diff <= 0:
            exceptions.append((file, diff))
    assert exceptions == ([] if is_tree else [("CINMS17C-111123", d) for d in (-4, -3, -2, -5)])
    negatives = []
    for policy, budget in product(("uniform", "shifted", "short", "hour"), BUDGETS):
        for metric in ("half", "complete"):
            assert min(changes(policy, budget, metric)) > 0
        for seed, diff in zip(seeds, changes(policy, budget)):
            if diff <= 0:
                negatives.append((seed, policy, budget, diff))
    assert negatives == (
        []
        if is_tree
        else [
            (20261215, "uniform", 20, -9),
            (20261215, "shifted", 20, -3),
            (20261215, "hour", 20, -24),
        ]
    )

    allocation, ordering, paths = [], [], []
    for seed, budget, metric in product(seeds, BUDGETS, ("any", "half", "complete")):
        a, b, c, d = [
            count(seed, m, p, budget, metric=metric)
            for p, m in product(("file", "swapped"), methods)
        ]
        slots = ((c - a) + (b - d)) / 2
        rank = ((d - a) + (b - c)) / 2
        assert slots + rank == b - a
        if budget == 10 and metric == "any":
            if seed == seeds[0]:
                expected = (1084, 1429, 1314, 1155) if is_tree else (1174, 1028, 1015, 1167)
                assert (a, b, c, d) == expected
            allocation.append(slots)
            ordering.append(rank)
            paths.append((c - a, b - d, d - a, b - c))
    path_ranges = [span(path) for path in zip(*paths)]
    if is_tree:
        assert path_ranges == [(181, 296), (210, 359), (70, 108), (95, 171)]
    else:
        assert path_ranges == [(-159, -107), (-139, -99), (-7, 25), (13, 30)]
    assert span(allocation) == ((197.5, 327.5) if is_tree else (-149, -103))
    assert span(ordering) == ((82.5, 139.5) if is_tree else (3, 27.5))
    print(
        f"Ten-minute quotas at 10% review, {family}, change in marks reached", *changes("uniform")
    )
    print(
        "Allocation and ordering contributions to the file comparison",
        span(allocation),
        span(ordering),
    )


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
    linear = table("pacific-linear", "seed method budget recording", 180)
    compare_classifiers(controls, linear, sources)
    review_windows(sources, controls, linear)
    for scope, expected in (("archive", (27, 35)), ("sections", (14, 12))):
        runs = tuple(
            sum(queues[scope, "transfer", m, 10, f]["any_in_run"] for f in files)
            for m in ("current", "relative")
        )
        assert runs == expected
        print(f"California {scope}, runs reached", *runs)


def casey():
    rows = table("casey", "family method policy budget observer category", 216)
    days = table("casey-sensitivity", "observer family policy", 12)
    policies = ("uniform", "file", "month")
    methods = ("current", "relative")
    families = ("trees", "logistic")
    quotas = {5: 6652, 10: 13121, 20: 26239}
    eligible = {"A": (413, 104), "B": (1912, 264)}
    metrics = "any half complete"
    for family, method, policy, budget, observer in product(
        families, methods, policies, BUDGETS, eligible
    ):
        key = family, method, policy, budget, observer
        parts = [rows[key + (category,)] for category in (20, "20Plus")]
        combined = rows[key + ("both",)]
        assert tuple(r["annotations"] for r in parts) == eligible[observer]
        assert totals(parts, "annotations " + metrics) == values(combined, "annotations " + metrics)
        for row in [*parts, combined]:
            assert row["selected"] == quotas[budget]
            assert 0 <= row["complete"] <= row["half"] <= row["any"] <= row["annotations"]

    file_gains = []
    month_gains = []
    for family, method, budget, observer in product(families, methods, BUDGETS, eligible):
        uniform, file, month = [
            rows[family, method, p, budget, observer, "both"]["any"] for p in policies
        ]
        file_gains.append(file - uniform)
        month_gains.append(month - file)
    assert len(file_gains) == 24 and (min(file_gains), max(file_gains)) == (19, 60)
    assert sum(d > 0 for d in month_gains) == 21 and month_gains.count(0) == 1
    assert sorted(d for d in month_gains if d < 0) == [-28, -12]

    # Counts and omission ranges in policy order at 10% review.
    expected = {
        ("A", "trees"): [(118, 131, 2, 15), (163, 174, 0, 16), (172, 209, 15, 38)],
        ("A", "logistic"): [(125, 146, 11, 22), (144, 186, 17, 43), (211, 255, 22, 44)],
        ("B", "trees"): [(338, 399, 48, 63), (386, 458, 54, 75), (480, 582, 58, 105)],
        ("B", "logistic"): [(382, 447, 48, 69), (414, 507, 65, 95), (629, 677, 11, 54)],
    }
    for (observer, family), comparisons in expected.items():
        changes = []
        for policy, reference in zip(policies, comparisons):
            for budget in BUDGETS:
                base, local = [rows[family, m, policy, budget, observer, "both"] for m in methods]
                assert all(local[k] > base[k] for k in metrics.split())
            row = days[observer, family, policy]
            assert values(row, "days largest_day") == ((10, 191) if observer == "A" else (45, 493))
            assert row["annotations"] == sum(eligible[observer])
            assert values(row, "current relative omit_low omit_high") == reference
            for method in methods:
                assert row[method] == rows[family, method, policy, 10, observer, "both"]["any"]
                assert row[method] == row["both"] + row[method + "_only"]
            assert 0 <= row["both"] <= min(row["current"], row["relative"])
            assert row["current"] + row["relative_only"] <= row["annotations"]
            wins, ties, losses = values(row, "wins ties losses")
            assert min(wins, ties, losses) >= 0 and wins + ties + losses == row["days"]
            delta = row["relative"] - row["current"]
            changes.append(delta)
            peak = delta - row["omit_low"]
            trough = delta - row["omit_high"]
            assert (peak > 0) == (wins > 0) and (trough < 0) == (losses > 0)
            assert wins + losses * trough <= delta <= wins * peak - losses
            assert -row["current_only"] <= trough <= peak <= row["relative_only"]
            assert max(abs(peak), abs(trough)) <= row["largest_day"]
        print(
            "Casey",
            observer,
            family,
            "any-overlap changes at 10% for ten-minute, file and month quotas",
            *changes,
        )
    exception = [rows["trees", m, "uniform", 10, "B", "20Plus"] for m in methods]
    assert [values(r, metrics) for r in exception] == [(65, 56, 30), (63, 56, 32)]
    print("Casey B, 20Plus, trees at 10%, ten-minute quotas", *[r["any"] for r in exception])

    casey_breadth(rows, days)


def casey_breadth(original, days):
    keys = "family method policy budget observer gap"
    breadth = table("casey-breadth", keys, 216)
    reserve = table("casey-reserve", keys, 72)
    random = table("casey-random", "observer budget policy gap", 54)
    gaps = (30, 60, 300)
    groups = {"A": (56, 32, 15), "B": (500, 305, 90)}
    subjects = list(product(("trees", "logistic"), ("current", "relative"), ("A", "B")))
    below = {"A": 0, "B": 0}
    outcomes = "reached days_hit first_hit groups_hit group_first_hit"

    def check_targets(series, observer, support):
        previous = None
        for row, total in zip(series, groups[observer]):
            reached, dates, first, touched, starts = map(float, values(row, outcomes))
            assert row["selected"] == support["selected"]
            assert 0 <= first <= dates <= support["days"]
            assert dates <= touched <= min(total, reached) and reached <= support["annotations"]
            assert first <= starts <= touched
            if previous:
                assert values(previous, "reached days_hit first_hit") == values(
                    row, "reached days_hit first_hit"
                )
                assert touched <= float(previous["groups_hit"]) and starts <= float(
                    previous["group_first_hit"]
                )
            previous = row

    for (family, method, observer), budget in product(subjects, BUDGETS):
        for policy in ("uniform", "file", "month", "reserve"):
            key = family, method, policy, budget, observer
            scope = "file" if policy == "reserve" else policy
            baseline = original[family, method, scope, budget, observer, "both"]
            data = reserve if policy == "reserve" else breadth
            series = [data[key + (gap,)] for gap in gaps]
            support = series[1]
            assert support["days"] == days[observer, family, scope]["days"]
            assert values(support, "selected annotations") == values(
                baseline, "selected annotations"
            )
            for row, count in zip(series, groups[observer]):
                assert values(row, "days annotations") == values(support, "days annotations")
                assert row["groups"] == count
            check_targets(series, observer, support)
            if policy == "reserve":
                continue
            assert support["reached"] == baseline["any"]
            means = [random[observer, budget, policy, gap] for gap in gaps]
            check_targets(means, observer, support)
            assert support["reached"] > float(means[1]["reached"])
            below[observer] += support["days_hit"] < float(means[1]["days_hit"])

    assert below == {"A": 24, "B": 1}
    print("Casey original queues above random mean on marks 72/72. Below mean on dates", below)
    casey_exchanges(breadth, subjects)
    casey_reserve(breadth, reserve, subjects)


def casey_exchanges(breadth, subjects):
    exchange = table("casey-exchanges", "family method budget observer before after", 48)
    pairs = (("uniform", "file"), ("file", "month"))
    example = [
        values(breadth["logistic", "relative", policy, 10, "B", 60], "reached days_hit first_hit")
        for policy in ("uniform", "file", "month")
    ]
    assert example == [(447, 34, 15), (507, 32, 13), (677, 30, 14)]
    change = exchange["logistic", "relative", 10, "B", "uniform", "file"]
    assert values(change, "dates_added dates_lost") == (1, 3)
    counts = {}
    for (before, after), budget in product(pairs, BUDGETS):
        same_dates = []
        changes = []
        for family, method, observer in subjects:
            row = exchange[family, method, budget, observer, before, after]
            left, right = [
                breadth[family, method, p, budget, observer, 60] for p in (before, after)
            ]
            for field, prefix in (("days_hit", "dates"), ("first_hit", "firsts")):
                added, lost = row[prefix + "_added"], row[prefix + "_lost"]
                assert 0 <= lost <= left[field] and 0 <= added <= right[field]
                assert left[field] - lost == right[field] - added
                assert left[field] + added <= left["days"]
            if row["dates_added"] == row["dates_lost"] > 0:
                same_dates.append(row["dates_added"])
            changes.append(tuple(right[k] - left[k] for k in ("reached", "days_hit", "first_hit")))

        counts[before, budget] = [
            (sum(d > 0 for d in diffs), diffs.count(0), sum(d < 0 for d in diffs))
            for diffs in zip(*changes)
        ]
        if budget == 10:
            assert same_dates == ([1, 1, 1] if before == "uniform" else [2])
            if before == "uniform":
                assert sum(d < 0 and f < 0 for _, d, f in changes) == 1
            print(
                f"Casey {before} to {after}, 10%, wins/ties/losses for marks, dates and firsts",
                *counts[before, budget],
            )
    assert counts == {
        ("uniform", 5): [(8, 0, 0), (2, 4, 2), (5, 1, 2)],
        ("uniform", 10): [(8, 0, 0), (0, 6, 2), (3, 3, 2)],
        ("uniform", 20): [(8, 0, 0), (2, 4, 2), (5, 3, 0)],
        ("file", 5): [(5, 1, 2), (2, 4, 2), (2, 1, 5)],
        ("file", 10): [(8, 0, 0), (5, 1, 2), (6, 0, 2)],
        ("file", 20): [(8, 0, 0), (5, 2, 1), (6, 2, 0)],
    }
    for gap, losses in ((30, 8), (60, 3), (300, 2)):
        differences = [
            breadth[f, m, "file", 10, o, gap]["groups_hit"]
            - breadth[f, m, "uniform", 10, o, gap]["groups_hit"]
            for f, m, o in subjects
        ]
        assert sum(d < 0 for d in differences) == losses


def casey_reserve(breadth, reserve, subjects):
    passed = []
    for budget in BUDGETS:
        results = []
        monthly = []
        for family, method, observer in subjects:
            new = reserve[family, method, "reserve", budget, observer, 60]
            file = breadth[family, method, "file", budget, observer, 60]
            month = breadth[family, method, "month", budget, observer, 60]
            results.append(
                (
                    new["reached"] > file["reached"],
                    new["days_hit"] >= file["days_hit"],
                    new["first_hit"] >= file["first_hit"],
                )
            )
            monthly.append(new["reached"] - month["reached"])
        passed.append(sum(all(result) for result in results))
        if budget == 10:
            assert [sum(col) for col in zip(*results)] == [7, 7, 5]
            assert (min(monthly), max(monthly)) == (-79, -19)
    assert passed == [3, 4, 7]
    print("Casey reserve rule, comparisons meeting all three criteria at 5%, 10% and 20%", passed)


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
    casey()
    cape()
    subprocess.run([sys.executable, "-I", ROOT / "clock/verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "clock/transfer/verify.py"], check=True)
    for study in ("upcalls", "clock/receivers", "clock/limits"):
        subprocess.run([sys.executable, "-I", ROOT / study / "verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "backwards/verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "one-bit/verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "one-bit/transfer/verify.py"], check=True)
    subprocess.run([sys.executable, "-I", ROOT / "one-bit/transfer/pacific/verify.py"], check=True)
