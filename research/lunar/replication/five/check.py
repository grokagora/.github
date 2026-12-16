"""Recompute the registered screening, calibration and independent-channel decisions offline."""

import csv
import hashlib
import json
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCKS = {
    "prediction.md": "e075f143227580550b9a8289a04bdeba9dc4a458e89abcf5b6fed44438732b43",
    "forecasts.csv": "7c6168c2f18dcbf4f0396bda482326847197709510c243ed0aaa18ccf021edb9",
    "audit.md": "b312d8a4f9117f2ec0a33ed569df7b8a557df9d9b560d45ae9249a9c438d39a8",
    "alternatives.md": "2b51b2a8148b1b83c27c46a6a763dd921d048898010e7191dd65c71181b2da38",
    "selected.csv": "6b75e5e2c4b55b075b7ddfe277529236486407bcee162a2e22e71a523723cc6c",
    "tapes.csv": "2d2dc3cfc12f332a41fc835092ce6a1a328a50cba932fc9d00fc8d889c6a04cb",
    "horizontal.csv": "1c16a00fdc82004f542fa68d45a931c986fa7d2d9da8d61fe78bdb81d7fb2f5a",
    "vertical.csv": "a867a2831318492548d259fa20c380eed49cbadd06d32fef66ff46b0a1927297",
    "training.md": "75f6d9d44c39ff0c238159d755a55f91727d06ed9dad1f38d7ae594b28d8029a",
    "dates.txt": "295478ccdc639ff9c0749cd828e0f9dff7374d1bf9fa1101f62d63ffa425e0cd",
    "offsets.csv": "c1e2514825599dba5cef5751943741c79d1c25fe897a3da58f3897c0d7666560",
    "protocol.md": "7c0f686eaed8abb29e0d00a015ed13ebb479558d3490c37e75c277b4f65c6449",
    "calibration.csv": "bacd793a8d843cf9752b4206e14f7b041d59c075a72b4fa14966f748fb2485ca",
}
GROUPS = {"A6", "A7", "A22", "A74"}
LIMITS = {"primary": 6, "secondary": 2, "control": 2}


def rows(filename):
    with (HERE / filename).open() as source:
        return list(csv.DictReader(source))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def seconds(day, anchor):
    return datetime.strptime(day, "%Y-%j").toordinal()*86400+float(anchor)


def score(row):
    x = [float(row[k])*int(row["sign"]) for k in ("early_15", "early_16", "late_15", "late_16")]
    a, b, c, d = x
    total = sum(x)/2
    require(abs(total-float(row["score"])) < .000002, "Score mismatch")
    require(min(a+b, c+d, a+c, b+d) >= 1.999999 and total >= 6.999999, "Score threshold")
    return total


def screen():
    days = (HERE / "dates.txt").read_text().splitlines()
    coverage = rows("coverage.csv")
    require(days == [r["day"] for r in coverage] and len(set(days)) == 110, "Date list")
    for r in coverage:
        require(0 <= float(r["unlisted_s"]) <= float(r["valid_s"]) <= 86400, "Coverage")
    catalog = [r for r in rows("catalog.csv") if r["actual"] in GROUPS]
    hits = [r for r in catalog if r["actual"] == r["family"]]
    require(len(catalog) == 20, "Validation count")
    entries = [r["event"] for r in rows("../../events.csv")]
    times = [seconds(k[:8], int(k[9:11])*3600 + int(k[11:])*60) for k in entries]
    peaks = sorted(rows("peaks.csv"), key=score, reverse=True)
    counts, chosen, used = Counter(), [], []
    for r in peaks:
        pool, family = r["pool"], r["family"]
        t = seconds(r["day"], r["anchor_s"])
        require(family in GROUPS and r["day"] in days, "Unexpected source or date")
        if pool == "primary":
            require(all(abs(t-v) > 1800 for v in times), "Catalog overlap")
        elif pool == "secondary":
            require(r["actual"] not in GROUPS, "Known target")
        else:
            require(pool == "control" and r["actual"] == family, "Control source")
        if counts[pool, family] >= LIMITS[pool] or any(abs(t-u) < 1800 for u in used):
            continue
        counts[pool, family] += 1
        used.append(t)
        chosen.append(r)
    require(chosen == rows("selected.csv"), "Peak ranking")
    print(f"{len(hits)}/20 known starts matched, {len(chosen)} total follow-up times")
    return chosen


def fraction(row, limit):
    if not row["tail"]:
        require(not row["at_least_as_high"], "Missing fraction")
        return False
    n, high = int(row["shifts"]), int(row["at_least_as_high"])
    p = (1 + high)/(1 + n)
    require(0 <= high <= n and f"{p:.8f}" == row["tail"], "Invalid time-shift result")
    return n >= 10000 and p <= limit


def key(r):
    return r["pool"], r["day"], r["anchor_s"], r["family"], r["sign"]


def passive(chosen):
    targets = {key(r) for r in chosen}
    both = set(targets)
    for name, stations in (("horizontal", ("s12", "s14")), ("vertical", ("s12", "s15", "s16"))):
        tests = rows(name+".csv")
        require(len(tests) == len(targets) and {key(r) for r in tests} == targets, "Lost selection")
        for r in tests:
            decision = fraction(r, .01) and all(float(r[s]) > 0 for s in stations)
            require(decision == int(r["passes"]), "PSE outcome")
            if not decision:
                both.discard(key(r))
    print("Passing both PSE checks", dict(Counter(k[0] for k in both)))
    return both


def gravimeter(chosen, both):
    trained = Counter()
    for r in rows("calibration.csv"):
        decision = fraction(r, .01)
        require(int(r["meets_rank"]) == decision, "Calibration mismatch")
        trained[r["family"]] += int(decision)
    require(len(trained) == 4 and min(trained.values()) >= 2, "Uncalibrated source")
    tests = [key(r) for r in chosen if key(r) in both or r["pool"] == "control"]
    require(tests == [key(r) for r in rows("tapes.csv")], "Tape list")
    outcomes = rows("lsg.csv")
    require(len(outcomes) == len(tests), "Missing independent readout")
    hits = []
    for r, k in zip(outcomes, tests, strict=True):
        pool, day, anchor, family, sign = k
        require((r["kind"], r["id"], r["aligned_s"], r["family"], r["sign"]) == k, "Wrong alignment")
        test = fraction(r, .01 if pool == "control" else .05/32)
        decision = test and float(r["correlation"])*int(sign) > 0
        require(int(r["meets_rank"]) == decision, "S17 outcome")
        if decision and k in both:
            hits.append(k)
    print("Five-station passes", hits)
    return {(r[1], r[2]): r[3] for r in hits if r[0] != "control"}


def audit(hits):
    records = rows("rivals.csv")
    training = {r["event"] for r in rows("offsets.csv")}
    require(not any(r["event"] in training for r in records), "Training leakage")
    for (day, anchor), family in hits.items():
        group = [r for r in records if r["day"] == day and r["anchor_s"] == anchor]
        require(len(group) == len({r["event"] for r in group}) == 190, "Comparison count")
        others = [float(r["mean"]) for r in group if r["mean"] and r["source"] != family]
        same = [float(r["mean"]) for r in group if r["mean"] and r["source"] == family]
        require(len(others) >= 159 and sum(v > max(others) for v in same) == 6, "Source check")
        tapes = [r for r in rows("telemetry.csv") if r["day"] == day and r["anchor_s"] == anchor]
        require({r["station"] for r in tapes} == {"12", "14", "15", "16", "17"}, "Station coverage")
        require(all(int(r["blocks"]) and not any(int(r[k]) for k in
                    ("copies_same", "copies_training", "synthetic_times")) for r in tapes), "Telemetry")
        if family == "A74":
            kept = [r for r in rows("components.csv") if r["day"] == day and r["anchor_s"] == anchor]
            require(len(kept) == 19 and sum(float(r["without_glitches_or_rails"]) > 0
                                           for r in kept) >= 18, "Sensitivity")
    require(len(hits) == 4, "Candidate count")
    for r in rows("stations.csv"):
        require(fraction(r, .01) and float(r["s12"]) > 0 and float(r["s16"] or 1) > 0, "Exclusion")


def waveforms():
    data = json.loads((HERE / "waveforms.json").read_text())
    require(data["anchor_utc"] == "1976-03-11T23:23:08.875Z" and data["window_s"] == [120, 600], "Display")
    require([r["station"] for r in data["stations"]] == ["S12", "S14", "S15", "S16", "S17"], "Channels")
    for r in data["stations"]:
        size = 480*r["rate_hz"]
        x, y = r["candidate"], r["template"]
        require(len(x) == len(y) == size, "Sample count")
        for trace in (x, y):
            require(abs(math.fsum(trace)/size) < 1e-6 and abs(math.fsum(v*v for v in trace)/size-1) < 1e-6,
                    "Unnormalized display")
        require(abs(math.fsum(a*b for a,b in zip(x,y))/size-r["correlation"]) < 1e-6, "Display score")


def challenge():
    forecasts = {r["event"]: r for r in rows("forecasts.csv")}
    tests = rows("challenge.csv")
    require(len(forecasts) == 4 and len(tests) == 8, "Forecast count")
    for event, forecast in forecasts.items():
        subset = {r["templates"]: r for r in tests if r["event"] == event}
        require(set(subset) == {"original", "candidates"}, "Missing comparator")
        require(int(forecast["eligible"]) and score(forecast) >= 7, "Weak forecast")
        for group, r in subset.items():
            ok = fraction(r, .05/4) and abs(float(r["lag_s"])) <= .25
            ok = ok and float(r["correlation"])*int(forecast["sign"]) > 0
            if group == "candidates":
                ok = ok and min(float(r["march"]), float(r["may"])) > 0
            require(ok and int(r["passes"]) == 1, "Transfer outcome")
        require(float(subset["original"]["correlation"]) > float(subset["candidates"]["correlation"]),
                "Comparator claim")
    print("Both candidate waveforms contributed positively in all four S17 predictions")


if __name__ == "__main__":
    for name, digest in LOCKS.items():
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, name)
    selections = screen()
    audit(gravimeter(selections, passive(selections)))
    waveforms()
    challenge()
