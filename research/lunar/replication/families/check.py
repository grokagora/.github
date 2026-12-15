"""Recompute the source, eligibility and independent-station decisions from the tables."""

import csv
import hashlib
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCKS = {
    "protocol.md": "c53faf6297ac677073dcfd234b3de6142864e6f62ad6c1aa1b7d59a2e33efbe4",
    "design.py": "71e791d7fe7e353cda3755a65b230cfbb934c3bb2e823f1056139d4baebb0290",
    "classify.py": "6e130aaa2e0a8b46b8e9d58c8a2b589f0b10de2c83ca06060ae874ac8515f81d",
    "picks.csv": "ec6849723a06e76e2997b77cc5453259e0a0f2ed18af06f605bed18f4dabc9e0",
    "comparisons.csv": "320ecd84bb6bb71f613ad2a508243b1fa0a5828defe84bf5454bedea235b8253",
    "classifications.csv": "0b9dfb409f03a05f2b057f261cfa381cb984fe32cbb3fa3aae67e937426fed07",
    "gravity/protocol.md": "c79dde349ccf690131a4d375def89c8514b01fe8ba41f483481d3f74e65b3dab",
    "gravity/predictions.csv": "0457b283562d582f7c9e54348a5880bd4710fc4d61054f41c79c88f255441007",
    "gravity/vertical.md": "c62fd494d1cb36865078b4581204ba8aaf01d4f599ba752f93a8cfbc9bad2191",
}
FAMILIES = ("A7", "A22", "A74")


def rows(path):
    with (HERE / path).open() as source:
        return list(csv.DictReader(source))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def validate_screen():
    catalog = [datetime.strptime(r["event"], "%Y-%j-%H%M") for r in rows("../../events.csv")]
    seen = defaultdict(list)
    for row in rows("picks.csv"):
        day = row["day"]
        t = datetime.strptime(day, "%Y-%j") + timedelta(seconds=float(row["anchor_s"]))
        require(all(abs(t - c) > timedelta(minutes=30) for c in catalog), f"Listed peak {t}")
        require(all(abs(t - c) >= timedelta(minutes=30) for c in seen[day]), f"Repeated peak {t}")
        seen[day].append(t)
        x, y = (float(row[k]) * int(row["sign"]) for k in ("s15_z", "s16_z"))
        z = (x+y)/math.sqrt(2)
        require(min(x, y) >= 3 and z >= 8 and abs(z - float(row["screen"])) < .00002, day)
    coverage = rows("coverage.csv")
    require(len({r["day"] for r in coverage}) == len(coverage) == 15, "Date count")
    for row in coverage:
        require(len(seen[row["day"]]) == int(row["selected"]) <= 3, "Screen budget")
        require(0 <= float(row["eligible_s"]) <= float(row["valid_s"]) <= 86400, "Coverage")


def classify(group):
    scores = {family: [] for family in FAMILIES}
    require(len({r["reference"] for r in group}) == len(group) == 9, "Reference count")
    for r in group:
        if not r["score"]:
            continue
        require(abs(float(r["lag_s"])) <= 120 and int(r["sign"]) in (-1, 1), "Lag or sign")
        v = [float(r[key]) for key in ("early_15", "early_16", "late_15", "late_16")]
        score = float(r["score"])
        require(abs(min(sum(v[:2]), sum(v[2:]))/2 - score) <= 1.1e-8, "Coda score")
        scores[r["label"]].append((score, r["reference"], min(v)))
    if min(map(len, scores.values())) < 2:
        return "", "incomplete"
    for items in scores.values():
        items.sort(reverse=True)
    label = max(scores, key=lambda k: scores[k][1][0])
    score = scores[label][1][0]
    rival = max(v[0][0] for k, v in scores.items() if k != label)
    if score < .06 or score <= rival or min(x[2] for x in scores[label][:2]) <= 0:
        return "", "abstain"
    return label, "match"


def sources():
    groups = defaultdict(list)
    for r in rows("comparisons.csv"):
        groups[r["day"], r["anchor_s"]].append(r)
    decisions = rows("classifications.csv")
    for r in decisions:
        outcome = classify(groups.pop((r["day"], r["anchor_s"])))
        require(outcome == (r["prediction"], r["status"]), r["day"])
    require(not groups, "Missing decision")
    controls = [r for r in decisions if r["kind"] == "positive"]
    negatives = [r for r in decisions if r["kind"] == "negative"]
    require(Counter(r["actual"] for r in controls) == {k: 5 for k in FAMILIES}, "Controls")
    require(len(negatives) == 72, "Negative controls")
    passed = set()
    for family in FAMILIES:
        hits = [r for r in controls if r["prediction"] == family]
        errors = sum(r["actual"] != family for r in hits)
        wrong = sum(r["prediction"] == family for r in negatives)
        print(f"{family} recovered {len(hits)-errors}/5 with {errors} other labels and {wrong}/72 negatives")
        if len(hits) >= 2 and errors == 0 and wrong <= 1:
            passed.add(family)
    require(passed == {"A22", "A74"}, "Family eligibility")
    return {(r["day"], r["anchor_s"], r["prediction"]) for r in decisions
            if r["kind"] == "unlisted" and r["prediction"] in passed}


def tail(row, cutoff):
    if not row["tail"]:
        require(not row["at_least_as_high"], "Missing fraction")
        return False
    n, high = int(row["shifts"]), int(row["at_least_as_high"])
    p = (1 + high) / (1 + n)
    require(0 <= high <= n and f"{p:.8f}" == row["tail"], "Invalid shift comparison")
    return n >= 10000 and p <= cutoff


def replication(targets):
    hits = 0
    for row in rows("followup.csv"):
        targets.remove((row["day"], row["anchor_s"], row["family"]))
        ok = tail(row, .05/45) and min(float(row[s]) for s in ("s12", "s14")) > 0
        require(int(row["pass"]) == ok, "Independent stations")
        hits += ok
    require(not targets and hits == 1, "Follow-up count")
    print("S12 and S14 passed at 1977-147 18:12:47 UTC")


def calibration():
    predictions = rows("gravity/predictions.csv")
    events = set()
    for r in predictions:
        eligible = bool(r["early"]) and min(float(r[k]) for k in ("early", "late")) >= .06
        require(int(r["eligible"]) == eligible, "Template threshold")
        if eligible:
            stamp = datetime.strptime(r["event"], "%Y-%j-%H%M")
            anchor = stamp.hour*3600 + stamp.minute*60 - float(r["lag_s"])
            require(anchor == float(r["aligned_s"]), "Template time")
            events.add(r["event"])
    require(len(predictions) == 8 and len(events) == 5, "Eligible predictions")
    return events


def gravity(events):
    controls = rows("gravity/calibration.csv")
    tests = rows("gravity/tests.csv")
    require({r["id"] for r in controls} == events, "Calibration records")
    require([float(r["aligned_s"]) for r in tests] == [65567, 67380], "Target times")
    for r in controls + tests:
        known = r["kind"] == "known"
        require(int(r["templates"]) == len(events) - known, "Gravimeter templates")
        ok = tail(r, .01 if known else .005)
        require(int(r["meets_rank"]) == ok, "Gravimeter decision")
    require(sum(int(r["meets_rank"]) for r in controls) == 5, "LSG calibration")
    require(not any(int(r["meets_rank"]) for r in tests), "LSG outcome")
    print("S17 recovered 5/5 aligned controls and neither test time")


def vertical(events):
    tests = rows("gravity/vertical.csv")
    require({r["id"] for r in tests if r["kind"] == "known"} == events, "Vertical controls")
    require([r["kind"] for r in tests[-2:]] == ["candidate", "catalog"], "Vertical tests")
    for row in tests:
        known = row["kind"] == "known"
        require(min(int(row[k]) for k in ("n12", "n15", "n16")) >= 3 - known, "Vertical references")
        require(abs(float(row["offset_s"])) <= (120 if row["kind"] == "catalog" else 0), "Vertical lag")
        ok = tail(row, .01 if known else .005)
        ok = ok and min(float(row[k]) for k in ("s12", "s15", "s16")) > 0
        require(int(row["meets_rank"]) == ok, "Vertical decision")
    require([int(r["meets_rank"]) for r in tests] == [1]*6 + [0], "Vertical outcomes")
    repeats = rows("gravity/repeats.csv")
    require(len(repeats) == 5 and all(int(r["blocks"]) and not int(r["copies"]) for r in repeats),
            "Raw counts")
    print("Vertical components recovered 5/5 aligned controls and only the 18:12:47 anchor")


def main():
    for path, digest in LOCKS.items():
        require(hashlib.sha256((HERE / path).read_bytes()).hexdigest() == digest, path)
    validate_screen()
    replication(sources())
    events = calibration()
    gravity(events)
    vertical(events)


if __name__ == "__main__":
    main()
