"""Replay the three-station, source and phase decisions from the transfer tables."""

import csv
import hashlib
import math
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
LOCKS = {
    "protocol.md": "a29f92c9447fbe57ba84ebaabe0a0516a43d5b0ea9b6fe769071a70c973e98e0",
    "dates.py": "d5fda41de0b5361fb23af1cf0c6923b26c998fb9e2bf09e119e21b2af81319aa",
    "transfer.py": "250a48255f8dc8a958b2246c8c1e93bf5206a3551e623c2729b89ec4dd93f51e",
    "picks.csv": "85270021624991efa498ae5c257bb3a3af2c0179bd2d8277f709c8ec2184c9a7",
    "catalog.csv": "3dd084d3ca70470d7bcc9ad184687c3bdfbf49147ab4e31cdbcfe78374ef0448",
}


def rows(folder, name):
    with (folder / name).open() as source:
        return list(csv.DictReader(source))


def tail(row, budget, prefix=""):
    high = row[prefix + "at_least_as_high"]
    if not high:
        if row[prefix + "tail"]:
            raise ValueError(f"Unverified tail at {row['day']}")
        return False
    n = int(row[prefix + "shifts"])
    p = (int(high) + 1) / (n + 1)
    if f"{p:.8f}" != row[prefix + "tail"] or not 0 <= int(high) <= n:
        raise ValueError(f"Invalid tail at {row['day']}")
    return n >= 10000 and p <= .05 / budget


def floor(row, keys, threshold):
    return all(float(row[k] or "-inf") >= threshold for k in keys)


def source_matches(records):
    if len({r["event"] for r in records}) != 178:
        raise ValueError("Reference list changed")
    valid = [r for r in records if r["mean"]]
    others = [r for r in valid if r["source"] != "A7"]
    if len(others) < 20 or not any(r["source"] == "A1" for r in others):
        return False
    best = max(float(r["mean"]) for r in others)
    return sum(r["source"] == "A7" and float(r["mean"]) > best
               and min(float(r["early"]), float(r["late"])) > 0 for r in valid) >= 2


def check(folder, locks, budget):
    for name, digest in locks.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed frozen input {name}")
    catalog = [datetime.strptime(r["event"], "%Y-%j-%H%M") for r in rows(HERE, "../../events.csv")]
    coverage = rows(folder, "coverage.csv")
    dates = {row["day"]: (row["cycle"], row["group"]) for row in coverage}
    pairs = {key[0] for key in dates.values() if key[0]}
    picks = rows(folder, "picks.csv")
    seen = defaultdict(list)
    for row in picks:
        day = row["day"]
        if dates[day] != (row["cycle"], row["group"]):
            raise ValueError(f"Calendar mismatch at {day}")
        if row["kind"] != "unlisted":
            continue
        t = datetime.strptime(day, "%Y-%j") + timedelta(seconds=float(row["anchor_s"]))
        if any(abs(t - start) <= timedelta(minutes=30) for start in catalog):
            raise ValueError(f"Catalog overlap at {t}")
        if len(seen[day]) >= 3 or any(abs(t - s) < timedelta(minutes=30) for s in seen[day]):
            raise ValueError(f"Invalid peak spacing at {t}")
        seen[day].append(t)
    records = defaultdict(list)
    for row in rows(folder, "sources.csv"):
        records[row["day"], row["anchor_s"]].append(row)
    screened = [r for r in picks + rows(folder, "catalog.csv") if int(r["pass_screen"])]
    scores = rows(folder, "scores.csv")
    if len(scores) != len(screened):
        raise ValueError("Follow-up count changed")
    wins = defaultdict(set)
    for row, pick in zip(scores, sorted(screened, key=lambda x: x["day"]), strict=True):
        if any(row[k] != v for k, v in pick.items()):
            raise ValueError(f"Frozen time changed at {row['day']}")
        three = (tail(row, budget) and floor(row, ("s15_z", "s16_z"), 3)
                 and float(row["screen"]) >= 8 and floor(row, ("s12_early_z",), 4)
                 and floor(row, ("s12_coda_z", "s15_coda_z", "s16_coda_z"), 3))
        four = tail(row, budget, "four_") and floor(row, ("s12_max", "s14_max"), 2.5)
        if int(row["three_stations"]) != three or int(row["four_stations"]) != four:
            raise ValueError(f"Decision changed at {row['day']}")
        if three and source_matches(records[row["day"], row["anchor_s"]]):
            if row["kind"] == "unlisted":
                wins[row["cycle"]].add(row["group"])
    positive = sum(wins[k] == {"target"} for k in pairs)
    negative = sum(wins[k] == {"control"} for k in pairs)
    n = positive + negative
    p = sum(math.comb(n, k) for k in range(positive, n + 1)) / 2**n
    for group in ("target", "control", "known"):
        hours = sum(float(r["joint_s"]) for r in coverage if r["group"] == group) / 3600
        subset = [r for r in picks if r["group"] == group]
        passed = sum(int(r["pass_screen"]) for r in subset)
        print(f"{group} {hours:.2f} h, {passed}/{len(subset)} screened")
    print(f"Discordant pairs {positive} versus {negative}, one-sided p = {p:.6f}")
    return scores, wins


if __name__ == "__main__":
    check(HERE, LOCKS, 108)
