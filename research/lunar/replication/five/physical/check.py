"""Recompute the decisions and compare the reported timings from the saved tables."""

import csv
import hashlib
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = ("17", "15", "16")
FAMILIES = ("A74", "A6", "A7", "A22")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def table(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream))


def edges():
    data = table("edges.csv")
    require(len(data) == 28, "Window count")
    lookup = {}
    for r in data:
        key = (r["day"], r["interval"], r["first"])
        require(key not in lookup, "Repeated comparison")
        lookup[key] = r
        count = int(r["shifts"])
        passed = False
        if r["as_high"]:
            above = int(r["as_high"])
            require(0 <= above <= count, key)
            rank = (1 + above)/(1 + count)
            require(r["tail"] == f"{rank:.8f}", key)
            passed = count >= 10000 and rank <= .0125 and min(float(r[k]) for k in ("r1", "r2")) > 0
        require(int(r["passes"]) == passed, key)

    def totals(kind, label):
        return sum(int(r["passes"]) for r in data
                   if (r["kind"], r["interval"], r["first"]) == (kind, label, "15"))

    for label, count in (("early", 1), ("late", 2), ("pre-early", 0), ("pre-late", 0)):
        require(totals("known", label) == (3 if count else 0), label)
        require(totals("candidate", label) == count, label)
    for day, n in (("1976-071", "76228"), ("1977-148", "68214")):
        row = lookup[day, "late", "15"]
        require((row["shifts"], row["as_high"], row["joint_peak_s"]) == (n, "0", "0.000"), day)
    require(lookup["1976-071", "pre-late", "12"]["passes"] == "1", "Ambiguous extra pair")


def timing():
    rows = table("timing.csv")
    require(len(rows) == 50, "Timing subsets")
    times = {(r["sample"], r["station"]): int(r["first_360"]) for r in rows}
    for subset, expected in (("known", [142, 164, 191]), ("candidates", [146, 170, 188])):
        require([times[subset, site] for site in SITES] == expected, subset)

    trials = table("controls.csv")
    sites = table("rises.csv")
    require(len(trials) == 8 and len(sites) == 24, "Test dimensions")
    for result in trials:
        target, family = result["target"], result["family"]
        obs = {r["station"]: r for r in sites if (r["target"], r["family"]) == (target, family)}
        predicted = [int(obs[s]["prediction_s"]) for s in SITES]
        measured = [int(obs[s]["rise_s"]) for s in SITES]
        timed = all(abs(a-b) <= 20 for a, b in zip(predicted, measured, strict=True))
        for i, j in combinations(range(3), 2):
            diff = predicted[i] - predicted[j]
            if diff and diff * (measured[i]-measured[j]) <= 0:
                timed = False
        full = timed and all(min(float(r["gain"]), float(r["cc"])) > 0 for r in obs.values())
        n = int(result["shifts"])
        high = int(result["full_shifts"])
        require(0 <= high <= int(result["timed_shifts"]) <= n == 2000, family)
        tail = (high+1)/(n+1)
        require(result["tail"] == f"{tail:.8f}", family)
        require((int(result["timed"]), int(result["positive_and_timed"])) == (timed, full), family)
        require(not (full and tail <= .01) and result["passes"] == "0", family)
    for label in ("A6", "A74"):
        for station in SITES:
            by_family = {r["family"]: float(r["cc"]) for r in sites
                         if r["target"] == label and r["station"] == station}
            require(set(by_family) == set(FAMILIES) and max(by_family, key=by_family.get) == label, station)
    for row in table("sensitivity.csv"):
        site, label = row["station"], row["target"]
        obs, = (r for r in sites if r["station"] == site and r["target"] == r["family"] == label)
        require(obs["rise_s"] == row["first_360"], site)
        ratio = float(row["fixed_gain"])/float(obs["gain"])
        require(abs(ratio - float(row["fraction_of_max"])) < 1e-7, site)


if __name__ == "__main__":
    for name, digest in {
        "protocol.md": "8cc97d366569f7c7aa3effb9d9a3208bf092392a61c200a246952c32dae31cd5",
        "rise.md": "5e2217d4d382e86b044e12654d534b314e95f8622ee3e8a642c5e490f92ff03a",
    }.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    edges()
    timing()
    print("Both late intervals pass. Neither April event clears the three-site timing rule.")
