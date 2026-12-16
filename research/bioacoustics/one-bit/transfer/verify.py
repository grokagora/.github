"""Reconcile playback votes, review counts and October quotas across the published tables."""

import csv
from collections import Counter
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def rows(name):
    with (ROOT / f"{name}.csv").open(newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def playback():
    groups = {
        "playback": {"Antarctica", "Azores"},
        "transfer": {"california", "casey_union", "stellwagen", "azores"},
    }
    totals = Counter()
    for prefix, scopes in groups.items():
        days = rows(f"{prefix}-days")
        table = rows(f"{prefix}-counts")
        for scope in sorted(scopes):
            for method in ("symmetric", "randomsymmetric"):
                (summary,) = [
                    r for r in table if r["scope"] == scope and r["method"] == method
                ]
                if scope == "Antarctica":
                    dates = [r for r in days if r["deployment"] != "october"]
                else:
                    archive = "october" if scope == "Azores" else scope
                    dates = [r for r in days if r["deployment"] == archive]
                subset = [r for r in dates if r["method"] == method]
                require(len(subset) == int(summary["dates"]), scope)
                for key in ("n", "right", "wrong", "ties", "all_n"):
                    value = sum(int(r[key]) for r in subset)
                    require(value == int(summary[key]), f"{scope} {method} {key}")
                    totals[method, key] += value
                n, right, wrong, ties = (
                    int(summary[k]) for k in ("n", "right", "wrong", "ties")
                )
                require(n == right + wrong + ties, scope)
                require(
                    isclose((right + ties / 2) / n, float(summary["accuracy"])), scope
                )
                totals[method, "all_signed"] += sum(
                    int(r["all_signed"]) for r in subset
                )
    for key, expected in zip(
        ("n", "right", "wrong", "ties", "all_n"), (78760, 62222, 12637, 3901, 2503998)
    ):
        require(totals["symmetric", key] == expected, key)
    for method, percent in (("symmetric", 81.48), ("randomsymmetric", 49.98)):
        score = (totals[method, "right"] + totals[method, "ties"] / 2) / totals[
            method, "n"
        ]
        require(round(100 * score, 2) == percent, method)
    require(
        round(50 + 50 * totals["symmetric", "all_signed"] / 2503998, 2) == 51.21,
        "all clips",
    )


def review():
    inventory = rows("inventory")
    require(len(inventory) == 11 and len(rows("seals")) == 462, "inventory")
    for key, expected in (("files", 6591), ("clips", 1352369), ("eligible", 1273277)):
        require(sum(int(r[key]) for r in inventory) == expected, key)
    counts = rows("counts")
    comparisons = rows("comparison")
    require(len(counts) == 756 and len(comparisons) == 54, "result rows")
    methods = {(r["scope"], r["budget"], r["method"]): r for r in counts}
    for row in comparisons:
        scope, budget = row["scope"], row["budget"]
        for key, name in (("bits", "bits"), ("best", row["winner"])):
            result = methods[scope, budget, name]
            require(
                result["any"] == row[key] and result["selected"] == row["selected"],
                scope,
            )
        bits, best, random = (float(row[k]) for k in ("bits", "best", "expected"))
        passed = (
            min(bits, best) > random
            and bits >= 0.9 * best
            and bits - random >= 0.9 * (best - random)
        )
        status = "no marks" if row["marks"] == "0" else "pass" if passed else "fail"
        require(status == row["status"], f"{scope} {budget}")
    sites = [
        r for r in comparisons if r["budget"] == "10" and not r["scope"][-1].isdigit()
    ]
    require(
        Counter(r["status"] for r in sites) == {"fail": 6, "no marks": 1},
        "site outcomes",
    )
    for key, expected in (("selected", 128703), ("marks", 17895), ("bits", 5745)):
        require(sum(int(r[key]) for r in sites) == expected, key)
    windows = {
        int(r["hours"]): r
        for r in rows("pooled-days")
        if r["method"] == "bits" and r["budget"] == "10"
    }
    for size, hits in ((1, 3260), (6, 3718), (24, 4660), (744, 8842)):
        record = windows[size]
        require(
            (int(record["selected"]), int(record["marks"]), int(record["any"]))
            == (52824, 9516, hits),
            size,
        )


if __name__ == "__main__":
    review()
    playback()
    print("Verified 11 deployments, 7 sites, 4 review windows and 6 playback groups.")
