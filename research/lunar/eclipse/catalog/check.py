"""Verify the window counts and temperature comparison without network access."""

import csv
import hashlib
import runpy
from collections import Counter
from operator import itemgetter
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCKS = {
    "hfe.csv": "31fb294d8a6c81146eb44169344264a9a2e3faed63b6166111d88ab8045f63c7",
    "snapshots.csv": "a05b0af6710740d4507b94662b265f2447ba0390595098723d02ee5cdd50cc9b",
    "../moons.csv": "fb893c077798230ce5fd8e74edad2bce557a34ba8a702cf4f79d12b31db8b1e7",
    "coverage.csv": "25a29334b7f706d27d0f640cc8e5d84002eba02eda881f7dcafe575e3616768c",
    "sources.csv": "85655ae7c114801ba017f4cfebd12ddaedca9d6bc4745e3b7959b90f9692e0a5",
}


def rows(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


def check_heat():
    model = runpy.run_path(str(HERE / "hfe.py"))
    data = rows("hfe.csv")
    if len(data) != 766 or Counter(r["flags"] for r in data) != {"0": 765, "1024": 1}:
        raise ValueError("Cable observations")
    result = model["table"](model["FIELDS"], model["minima"](data))
    if result != (HERE / "minima.csv").read_text():
        raise ValueError("Cable timing table")
    decision = model["decision"](rows("minima.csv"))
    errors = {"local_error_s": 229.75, "global_error_s": 4578.25, "delay_error_s": 378.25}
    if decision != (8, 1, 1, False, errors):
        raise ValueError("Cable timing decision")


def check():
    for name, digest in LOCKS.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input {name}")
    for name, content in runpy.run_path(str(HERE / "compare.py"))["files"]():
        if (HERE / name).read_text() != content:
            raise ValueError(f"Recount differs for {name}")

    matches = rows("matches.csv")
    coverage = rows("coverage.csv")
    key = itemgetter("eclipse_date", "station", "offset")
    if list(map(key, matches)) != list(map(key, coverage)):
        raise ValueError("Coverage order")
    counts = Counter()
    for r, clock in zip(matches, coverage, strict=True):
        group = "eclipse" if r["offset"] == "0" else "control"
        n = int(r["starts_p"])
        counts[group, "slots"] += 1
        counts[group, "active"] += n > 0
        for phase in ("p", "u", "total"):
            counts[group, phase] += int(r["starts_" + phase])
        if float(clock["att_p"]) >= 0.9 * int(clock["seconds_p"]):
            counts[group, "usable"] += 1
            counts[group, "filtered"] += n
    for group, expected in (("eclipse", (14, 12, 25, 15, 6, 13, 24)),
                            ("control", (52, 8, 9, 8, 1, 50, 6))):
        fields = ("slots", "active", "p", "u", "total", "usable", "filtered")
        if tuple(counts[group, k] for k in fields) != expected:
            raise ValueError(f"Changed totals for {group}")
    shifts = rows("shifts.csv")
    if [sum(int(r[str(i)]) for r in shifts) for i in range(-2, 3)] != [25, 7, 25, 10, 7]:
        raise ValueError("Shifted controls")
    check_heat()
    print("Verified 14 eclipse and 52 control intervals, clock table and 766 cable temperatures.")
    print("One of eight test station-dates eligible. One hit. Insufficient coverage.")


if __name__ == "__main__":
    check()
