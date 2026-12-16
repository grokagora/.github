"""Select untouched dates where the original and proposed labels trade places."""

import csv
import hashlib
import runpy
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
PLAN = runpy.run_path(str(HERE / "plan.py"))
AUDIT = runpy.run_path(str(HERE / "audit.py"))


def sample():
    excluded = {"1975-221", "1976-071", "1977-118", *(f"1977-{j}" for j in range(146, 154))}
    for name in ("matches", "coverage"):
        with (HERE.parent / "short" / f"{name}.csv").open() as f:
            excluded.update(r["date"] for r in csv.DictReader(f))
    with (HERE / "sample.csv").open() as f:
        excluded.update(r["day"] for r in csv.DictReader(f))
    choices = defaultdict(list)
    for pair in PLAN["pairs"](*PLAN["groups"](AUDIT["read_source"]())):
        day, _, _, _, end, original, proposed = pair
        if day < "1975" or day in excluded or end >= 86400:
            continue
        if {original, proposed} == {"1", "2"}:
            choices[day].append(pair)
    tests = []
    for day, entries in choices.items():
        valid = [(a, b) for a in entries for b in entries if a[4] <= b[3] and a[-1] != b[-1]]
        if valid:
            tests.append(valid[0])
    tests.sort(key=lambda t: hashlib.sha256(t[0][0].encode("ascii")).digest())
    return [window for pair in sorted(tests[:24]) for window in pair]


if __name__ == "__main__":
    print(PLAN["table"](PLAN["FIELDS"], sample()), end="")
