"""Audit the fixed predictions by lunar cycle, including every missed sunrise."""

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
SPLIT = datetime(1975, 7, 1)
READERS = ("bit", "value", "calendar", "coverage")
SITES = ("14", "15", "16")


def table(name):
    with (HERE / name).open() as source:
        return list(csv.DictReader(source))


def later(site):
    return [
        t
        for row in table("geometry/horizon.csv")
        if row["station"] == "S" + site
        and row["event"] == "sunrise"
        and (t := datetime.fromisoformat(row["utc"][:-1])) >= SPLIT
    ]


def matches():
    alarms = table("dawn_alarms.csv")
    for site in SITES:
        events = later(site)
        if len(events) != 28:
            raise ValueError(f"{site} has {len(events)} mornings")
        for method in READERS:
            picks = [
                datetime.fromisoformat(r["utc"])
                for r in alarms
                if r["station"] == site and r["reader"] == method
            ]
            if len(picks) != 28:
                raise ValueError(f"{method} returned {len(picks)} picks at station {site}")
            for i, t in enumerate(events):
                nearest = min(picks, key=lambda a: (abs(t - a), a))
                delta = int((nearest - t).total_seconds())
                yield site, i + 1, method, t.isoformat(), nearest.isoformat(), delta


def summary(rows):
    for reader in READERS:
        selected = [r for r in rows if r[2] == reader]
        errors = [abs(r[5]) for r in selected]
        hits = [sum(e <= minutes * 60 for e in errors) for minutes in (30, 60, 180)]
        counts = [sum(abs(r[5]) <= 3600 for r in selected if r[1] == i) for i in range(1, 29)]
        print(
            reader,
            "within 30, 60 and 180 min",
            *hits,
            "median min",
            round(median(errors) / 60, 1),
            "cycles matching 0,1,2,3 sites",
            [counts.count(i) for i in range(4)],
        )


def public():
    rules = json.loads((HERE / "dawn_rules.json").read_text())
    alarms = table("dawn_alarms.csv")
    terrain = json.loads((HERE / "geometry/sections.json").read_text())
    groups = []
    for site in SITES:
        rule = rules[site]["bit"]
        chosen = [r for r in alarms if r["reader"] == "bit" and r["station"] == site]
        peaks = [
            int((datetime.fromisoformat(r["utc"]) - SPLIT).total_seconds() // 1800) for r in chosen
        ]
        groups.append(
            {
                "station": site,
                "rule": {k: rule[k] for k in ("mean", "weight")},
                "peaks": peaks,
                "truth": [t.isoformat() + "Z" for t in later(site)],
                "terrain": terrain[site],
            }
        )
    return json.dumps({"stations": groups}, separators=(",", ":"), allow_nan=False) + "\n"


def verify_bytes():
    original = (HERE / "dawn.bin").read_bytes()
    if len(original) != 29628:
        raise ValueError("Check packed stream length")
    for i, station in enumerate(SITES):
        start = i * 9876
        bits = original[start : start + 4938]
        mask = original[start + 4938 : start + 9876]
        if any(b & ~m for b, m in zip(bits, mask, strict=True)):
            raise ValueError(f"Signal in missing slots for {station}")
        print(
            station,
            "valid",
            sum(v.bit_count() for v in mask),
            "ones",
            sum(v.bit_count() for v in bits),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    saved = HERE / "dawn_data.json"
    expected = public()
    if args.check:
        if saved.read_text() != expected:
            raise ValueError("Public sunrise data changed")
    else:
        saved.write_text(expected)
    verify_bytes()
    summary(list(matches()))
