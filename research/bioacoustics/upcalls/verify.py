"""Check the published right whale upcall aggregates and tables offline."""

import csv
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
METHODS = {
    "hybrid": "Original hybrid",
    "trees": "Trees alone",
    "two_stage": "Two stages",
    "full_fusion": "Full combination",
}


def table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_clips(report):
    sets = {
        ("buoy", "all"): ("Canadian buoy, 2019", 306, 56),
        ("mooring", "all"): ("Canadian mooring, 2018", 579, 341),
        ("cornell", "all"): ("Cornell", 30000, 7027),
        ("cornell", "unique"): ("Cornell, unique waveforms", 29361, 7021),
    }
    methods = ("single", "rising", "logistic", "forest")
    rows = defaultdict(dict)
    for row in table("clips.csv"):
        key = row["collection"], row["sample"]
        group, sample = key
        require(sample in {"all", "unique"}, f"Unexpected sample {key}")
        source = key if group == "cornell" else (group, "all")
        _, total, positives = sets[source]
        method = row["method"]
        require(method not in rows[key], f"Duplicate clip ranking {key} {method}")
        require(int(row["clips"]) == total and int(row["positive"]) == positives,
                f"Check clip population {key}")
        slots = (total + 99) // 100
        hits = int(row["positive_in_queue"])
        ap = Decimal(row["average_precision"])
        require(int(row["slots"]) == slots and 0 <= hits <= min(slots, positives),
                f"Invalid clip queue {key} {method}")
        require(0 <= ap <= 1, f"Invalid average precision {key} {method}")
        rows[key][method] = ap, hits

    require(len(rows) == 6, "Expected three sets before and after deduplication")
    for key, scores in rows.items():
        require(set(scores) == {*methods, "falling", "margin"}, f"Check methods {key}")
        require(scores["forest"][0] > scores["rising"][0], f"Check primary comparison {key}")
    for group in ("buoy", "mooring"):
        require(rows[group, "all"] == rows[group, "unique"], f"Check repeats in {group}")
        slots = (sets[group, "all"][1] + 99) // 100
        require(all(rows[group, "all"][k][1] == slots for k in methods), f"Check ties in {group}")
    for key, (name, total, positives) in sets.items():
        precision = " | ".join(f"{rows[key][k][0]:.4f}" for k in methods)
        require(f"| {name} | {positives:,} / {total:,} | {precision} |" in report,
                f"Check precision table for {name}")
    for sample, label in (("all", "All clips"), ("unique", "Unique waveforms")):
        scores = rows["cornell", sample]
        slots = (sets["cornell", sample][1] + 99) // 100
        counts = " | ".join(str(scores[k][1]) for k in methods)
        require(f"| {label} | {slots} | {counts} |" in report, f"Check queue for {label}")


def check():
    report = (ROOT / "README.md").read_text(encoding="utf-8")
    check_clips(report)
    totals = defaultdict(Counter)
    stages = defaultdict(Counter)
    gains = {}
    groups = {}
    seen = set()
    brunswick = None
    for row in table("groups.csv"):
        name = row.pop("group")
        stage = row.pop("series")
        tolerance = row.pop("tolerance_s")
        key = (name, tolerance)
        require(
            key not in seen and tolerance in {"1.0", "1.5", "2.0"},
            f"Unexpected row {key}",
        )
        seen.add(key)
        counts = {k: int(v) for k, v in row.items()}
        slots, candidates = (
            (250, 3200) if name == "Gulf of St. Lawrence" else (240, 3072)
        )
        require(
            (counts["review_clips"], counts["candidates"], counts["shortlist"])
            == (slots, candidates, 2 * slots),
            f"Budget mismatch for {key}",
        )
        n = counts["references"]
        require(
            groups.setdefault(name, (stage, n)) == (stage, n),
            f"Inconsistent group {name}",
        )
        require(
            all(0 <= counts[k] <= min(slots, n) for k in METHODS),
            f"Match count outside budget for {key}",
        )
        a, b, shared = counts["hybrid"], counts["two_stage"], counts["shared"]
        require(max(0, a + b - n) <= shared <= min(a, b), f"Invalid overlap for {key}")
        totals[tolerance].update(counts)
        if tolerance == "1.5":
            stages[stage].update(counts)
            gains[name] = b - a
            if name == "Brunswick":
                brunswick = counts

    require(
        len(seen) == 36 and len(groups) == 12,
        "Expected 12 groups at each of three tolerances",
    )
    require(
        Counter(stage for stage, _ in groups.values()) == {"initial": 7, "followup": 5},
        "Check series",
    )
    main = totals["1.5"]
    require(
        (main["review_clips"], main["references"]) == (2890, 3228), "Check denominators"
    )
    costs = {
        "hybrid": main["candidates"],
        "trees": 0,
        "two_stage": main["shortlist"],
        "full_fusion": main["candidates"],
    }
    for k, label in METHODS.items():
        matches = main[k]
        share = matches / main["references"]
        line = f"| {label} | {costs[k]:,} | {matches:,} | {share:.1%} |"
        require(line in report, f"Missing result {line}")
    reduction = 1 - costs["two_stage"] / costs["hybrid"]
    require(f"{reduction:.1%} fewer Perch evaluations" in report, "Check Perch count")

    for stage, title in (
        ("initial", "Initial seven"),
        ("followup", "Five additional days"),
    ):
        fields = ("references", "review_clips", *METHODS)
        values = " | ".join(f"{stages[stage][k]:,}" for k in fields)
        require(f"| {title} | {values} |" in report, f"Check {stage} results")
    followup = [gain for g, gain in gains.items() if groups[g][0] == "followup"]
    require(
        sum(followup) == 18 and min(followup) == 0, "Check gains on additional days"
    )
    require(
        (sum(n > 0 for n in gains.values()), sum(n == 0 for n in gains.values()))
        == (9, 2),
        "Check wins and ties",
    )
    require(
        gains["Brunswick"] == -1 and sum(gains.values()) - max(gains.values()) == 30,
        "Check group sensitivity",
    )
    for tolerance, counts in totals.items():
        a, b, shared = counts["hybrid"], counts["two_stage"], counts["shared"]
        line = f"| {tolerance} s | {a:,} | {b:,} | {shared:,} | {b - shared:,} | {a - shared:,} |"
        require(b - a == 43 and line in report, f"Check tolerance row {line}")

    measured = set()
    for row in table("brunswick.csv"):
        k = row["method"]
        require(
            k not in measured and int(row["runs"]) == 3, f"Check timing runs for {k}"
        )
        measured.add(k)
        low, mid, high = (Decimal(row[key]) for key in ("min_s", "median_s", "max_s"))
        require(
            0 < low <= mid <= high and int(row["matched"]) == brunswick[k],
            f"Check timing counts for {k}",
        )
        line = f"| {METHODS[k]} | {mid} s | {low}–{high} s | {brunswick[k]}/{brunswick['references']} |"
        require(line in report, f"Check timing row {line}")
    require(measured == {"hybrid", "trees", "two_stage"}, "Check timing methods")
    print(
        "Verified 12 groups at three tolerances, Brunswick timings and 36 short-clip rankings."
    )


if __name__ == "__main__":
    check()
