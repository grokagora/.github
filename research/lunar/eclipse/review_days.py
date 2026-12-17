"""Measure the background exposed when we remove the full-moon shortlist."""

import argparse
import csv
import gzip
import io
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
ORIGIN = datetime(1974, 1, 1)
COLUMNS = (
    "rank",
    "day",
    "peak",
    "score",
    "eclipse",
    "old_clip",
    "transition",
    "transition_h",
    "sites",
    "blocks14",
    "blocks15",
    "blocks16",
)
METHODS = ("search", "second", "adjacent", "uniform", "band", "energy")


def read(name):
    with (HERE / name).open() as fp:
        return list(csv.DictReader(fp))


def baseline():
    old = set()
    for r in read("wide.csv"):
        if r["method"] != "search":
            continue
        t = datetime.fromisoformat(r["begin"])
        for i in range(4):
            start = (t + timedelta(days=i)).replace(hour=0, minute=0)
            if start < t + timedelta(days=3):
                old.add(str(start.date()))
    events = {r["maximum"][:10]: r["kind"] for r in read("moons.csv") if r["kind"]}
    crossings = [
        (datetime.fromisoformat(r["utc"][:-1]), r["station"] + " " + r["event"])
        for r in read("geometry/horizon.csv")
    ]
    with gzip.open(HERE / "halfhours.csv.gz", "rt") as fp:
        counts = {s: [] for s in ["14", "15", "16"]}
        for row in csv.DictReader(fp):
            counts[row["station"]].append(int(row["blocks"]))
    return old, events, crossings, counts


def review(data):
    old, events, crossings, counts = baseline()
    for row in data:
        if not row["rank"]:
            continue
        date = row["day"]
        t = datetime.fromisoformat(row["peak"])
        nearest, label = min(crossings, key=lambda a: abs(t - a[0]))
        offset = (t - nearest).total_seconds() / 3600
        start = int((t - ORIGIN).total_seconds() / 1800) - 12
        blocks = [v[start : start + 24] for v in counts.values()]
        sites = sum(min(sum(x[6:18]), sum(x[:6] + x[18:])) >= 1080 for x in blocks)
        yield (
            row["rank"],
            date,
            row["peak"],
            row["score"],
            events.get(date, ""),
            int(date in old),
            label,
            f"{offset:.5f}",
            sites,
            *map(sum, blocks),
        )


def write(rows, check):
    output = io.StringIO()
    csv.writer(output, lineterminator="\n").writerows([COLUMNS, *rows])
    path = HERE / "background.csv"
    if check and path.read_text() != output.getvalue():
        raise ValueError("Check background.csv")
    if not check:
        path.write_text(output.getvalue())


def report(rows):
    for name in METHODS:
        selected = [r for r in rows if r["method"] == name]
        if len(selected) != 1369:
            raise ValueError(name)
        print(
            name, sum(bool(r["rank"]) for r in selected), sum(int(r["eligible"]) for r in selected)
        )
    data = sorted(
        (r for r in rows if r["method"] == "search" and r["rank"]), key=lambda r: int(r["rank"])
    )
    out = list(review(data))
    n = max(int(r[0]) for r in out if r[4] == "T")
    extra = sum(not r[5] for r in out)
    print(
        "Previously unexamined days",
        extra,
        "of",
        len(out),
        "above or at final total",
        sum(not r[5] for r in out[:n]),
    )
    for k in (10, n, len(out)):
        print(
            "top",
            k,
            "within a day of dawn/dusk",
            sum(abs(float(r[7])) <= 24 for r in out[:k]),
            "only two sites",
            sum(r[8] == 2 for r in out[:k]),
            "eclipses",
            sum(bool(r[4]) for r in out[:k]),
        )
    print(
        "Median valid blocks in top ten by site",
        [median(r[j] for r in out[:10]) for j in (9, 10, 11)],
    )
    for r in out[:10]:
        print(*r[:9])
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    write(report(read("days.csv")), args.check)
