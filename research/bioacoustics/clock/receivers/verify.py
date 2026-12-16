"""Check the published aggregate counts. No recordings or external packages required."""

import csv
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIN = {"band_30_54", "broadband", "falling", "rising", "white_burst"}
BLUE = {"broadband", "raw_band", "raw_burst", "white_band", "white_burst"}
FOREST = {"broadband", "count", "normalized", "peak", "raw_band", "rotated"}
EXPANDED = FOREST | {"advance", "delay"}
REPLAY = {"count", "advance", "delay", "rotated"}
SCORES = {
    "fin_coast": FIN,
    "fin_islands": FIN,
    "fin_expanded": FIN,
    "blue_coast": BLUE,
    "blue_islands": BLUE,
    "blue_new": BLUE,
    "blue_earlier": BLUE,
    "forest_initial": FOREST,
    "forest_holdout": FOREST,
    "forest_updated": EXPANDED,
    "forest_unseen": EXPANDED,
    "forest_repeat": EXPANDED,
    "forest_replay": REPLAY,
}


def require(ok, context):
    if not ok:
        raise ValueError(f"Inconsistent aggregate: {context}")


def table(name, keys):
    result = {}
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            key = tuple(row.pop(k) for k in keys)
            require(key not in result, key)
            require(
                all(v is not None and (v == "" or v.isdecimal()) for v in row.values()),
                key,
            )
            result[key] = {k: int(v) if v else None for k, v in row.items()}
    return result


def check_report(coverage, results):
    def triplet(group, score, rule):
        row = results[group, score, "present", rule]
        return (
            row["exact"],
            row["clock_error"] + row["wrong_recording"],
            row["declined"],
        )

    expected = []
    for group in (
        "fin_coast",
        "fin_coast",
        "fin_islands",
        "blue_coast",
        "blue_islands",
        "blue_new",
        "blue_earlier",
    ):
        score = "white_burst" if expected else "band_30_54"
        removed = results[group, score, "remove_one", "split"]["wrong_recording"]
        expected.append(
            [
                str(v)
                for v in (
                    coverage[group,]["queries"],
                    *triplet(group, score, "split"),
                    removed,
                )
            ]
        )
    for group, scores in (
        (
            "blue_new",
            ("white_burst", "white_band", "raw_burst", "raw_band", "broadband"),
        ),
        (
            "forest_holdout",
            ("count", "normalized", "peak", "raw_band", "broadband", "rotated"),
        ),
    ):
        for score in scores:
            expected.append(
                [
                    " / ".join(map(str, triplet(group, score, rule)))
                    for rule in ("full", "split")
                ]
            )
    reported = []
    for line in (ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| "):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if cells[1][0].isdigit():
                reported.append(cells[1:])
    require(reported == expected, "README outcome tables")


def main():
    coverage = table("coverage", ["group"])
    results = table("comparisons", ["group", "score", "condition", "rule"])
    paired = table("paired", ["group", "score", "alternative"])
    require(set(coverage) == {(g,) for g in SCORES}, "cohorts")
    expected = set()
    contrasts = set()
    for group, scores in SCORES.items():
        cohort = coverage[group,]
        n, days = cohort["queries"], cohort["days"]
        forest = group.startswith("forest")
        require(n <= cohort["windows"] <= cohort["candidates"], group)
        require(cohort["shifts"] == (1200 if forest else 708), group)
        require(
            cohort["empty_queries"]
            <= cohort["under_four"]
            <= n - cohort["at_least_twenty"],
            group,
        )
        conditions = ["present", "remove_one"]
        if forest or group.endswith(("coast", "earlier")):
            conditions.append("remove_group")
        for score, condition in product(scores, conditions):
            key = group, score, condition
            full, split = (results[(*key, rule)] for rule in ("full", "split"))
            for rule, row in (("full", full), ("split", split)):
                expected.add((*key, rule))
                require(
                    sum(
                        row[k]
                        for k in ("exact", "clock_error", "wrong_recording", "declined")
                    )
                    == n,
                    key,
                )
                if condition != "present":
                    require(row["exact"] + row["clock_error"] == 0, key)
                other = row["same_hour_other_receiver"]
                if group in ("blue_coast", "blue_earlier"):
                    require(other is not None and other <= row["wrong_recording"], key)
                    require(condition != "remove_group" or other == 0, key)
                else:
                    require(other is None, key)
            # A unique winner on both halves also wins on the sum.
            for k in ("exact", "clock_error", "wrong_recording"):
                require(split[k] <= full[k], (*key, k))
        reference = (
            "white_burst" if not forest else "count" if scores == FOREST else "advance"
        )
        for alt in scores - {reference}:
            key = group, reference, alt
            contrasts.add(key)
            p = paired[key]
            require(
                p["both_exact"] + p["score_only"] + p["alternative_only"] + p["neither"]
                == n,
                key,
            )
            require(p["days_ahead"] + p["days_tied"] + p["days_behind"] == days, key)
            for score, side in ((reference, "score"), (alt, "alternative")):
                exact = results[group, score, "present", "split"]["exact"]
                require(p["both_exact"] + p[side + "_only"] == exact, key)
                require(p[side + "_success_days"] <= min(days, exact), key)
    require(expected == set(results) and contrasts == set(paired), "comparison grid")

    check_report(coverage, results)

    with (ROOT / "diagnostics.csv").open(encoding="utf-8", newline="") as src:
        checks = {
            (r["group"], r["measure"]): float(r["value"]) for r in csv.DictReader(src)
        }
    absent = results["blue_coast", "white_burst", "remove_one", "split"]
    require(
        checks["blue_coast", "split_substitutions_at_plus_15s"]
        == absent["same_hour_other_receiver"]
        == 2,
        "substitutions",
    )
    require(checks["blue_coast", "fine_test_passes"] == 1, "fine timing")
    holdout = results["forest_holdout", "count", "present", "split"]
    require(
        checks["forest_holdout", "count_half_second_late"]
        == holdout["clock_error"]
        == 5,
        "timing errors",
    )
    require(
        100 * holdout["clock_error"] > coverage["forest_holdout",]["queries"],
        "one percent limit",
    )
    overlap = {k: v for (g, k), v in checks.items() if g == "forest_repeat"}
    require(
        overlap["seconds_above_0.90"] == overlap["overlap_seconds"] == 540, "duration"
    )
    require(
        0.96 < overlap["minimum_centered_similarity"] <= 1, "one-second similarities"
    )
    require(
        overlap["other_recordings"] == 10
        and max(overlap["similarity_at_zero"], overlap["maximum_other_similarity"])
        < overlap["similarity_at_fixed_shift"]
        <= 1,
        "fixed shift",
    )

    print(
        f"Checked {len(coverage)} groups, {len(results)} outcomes and {len(paired)} paired comparisons."
    )
    for group, score in (
        ("blue_coast", "white_burst"),
        ("blue_new", "white_burst"),
        ("forest_holdout", "count"),
        ("forest_updated", "advance"),
    ):
        row = results[group, score, "present", "split"]
        n = coverage[group,]["queries"]
        wrong = row["clock_error"] + row["wrong_recording"]
        print(
            f"{group} {row['exact']}/{n} exact, {wrong} wrong, {row['declined']} declined"
        )


if __name__ == "__main__":
    main()
