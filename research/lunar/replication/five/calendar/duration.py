"""Score Apollo 15 assignments using window lengths at each of its two sister stations."""

import argparse
import csv
import gzip
import hashlib
import io
from collections import Counter, defaultdict
from datetime import datetime
from itertools import groupby
from math import prod
from pathlib import Path

HERE = Path(__file__).parent
DIGESTS = {
    "14": "160018f23ce9338ce77c9c3707e85da27dce8456ea2ffc0c98e1b4816570d1a9",
    "15": "b960fb4e1f2e673f2ab1b75c5a6c423b038bc459c4148c302b1bce3c2b874dae",
    "16": "bb7dda58fd0655fc5446b7cf16d1c2f4a67c61f63f285408238f4647a27ab0ce",
}


def source(station):
    raw = gzip.decompress((HERE / f"sp{station}.csv.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != DIGESTS[station]:
        raise ValueError(f"Check source at station {station}")
    for row in csv.DictReader(io.StringIO(raw.decode("ascii"))):
        if row["Station"] != station:
            raise ValueError(row)
        if row["Start"] == "NaT":
            continue
        start, end = [datetime.strptime(row[k], "%d/%m/%Y %H:%M") for k in ("Start", "End")]
        label = datetime.strptime(row["YYYY"] + "-" + row["DOY"], "%Y-%j")
        if end < start:
            raise ValueError(row)
        yield start, end, label.date(), row["Type"]


def duration(a, b):
    return min(60, int((b - a).total_seconds() // 60))


def score(x, y):
    return 1 if x > y else 0 if x == y else -1


def compare(station, rows, pairs, days):
    bins, counts = Counter(), Counter()
    for start, end, label, kind in source(station):
        counts[kind] += 1
        bins[kind, duration(start, end)] += 1
    outcomes = defaultdict(Counter)
    rates = []
    for day, entries in groupby(rows, key=lambda row: row["start_utc"][:10]):
        current = list(entries)
        labels, lengths = [], []
        for r in current:
            old, new = r["nominal_type"], r["proposed_type"]
            if not new:
                continue
            minutes = duration(
                datetime.fromisoformat(r["start_utc"]), datetime.fromisoformat(r["end_utc"])
            )
            labels.append(new)
            lengths.append(minutes)
            if old == new or min(counts[old], counts[new]) < 20:
                continue
            lhs = (bins[new, minutes] + 1) * (counts[old] + 61)
            rhs = (bins[old, minutes] + 1) * (counts[new] + 61)
            outcomes[old, new][score(lhs, rhs)] += 1
        if len(set(labels)) < 2 or min(counts[k] for k in labels) < 20:
            continue
        # A rotation preserves the class counts, so the denominators cancel.
        products = [
            prod(1 + bins[labels[(i + shift) % len(labels)], n] for i, n in enumerate(lengths))
            for shift in range(len(labels))
        ]
        result = Counter(score(products[0], alternative) for alternative in products[1:])
        rate = (result[1] + result[0] / 2) / (len(labels) - 1)
        rates.append(rate)
        days.append((station, day, len(labels), result[1], result[0], result[-1], f"{rate:.8f}"))
    for (old, new), c in sorted(outcomes.items()):
        pairs.append((station, old, new, c[1], c[0], c[-1]))
    total = sum(outcomes.values(), Counter())
    votes = total[1] + total[0] / 2
    return (
        station,
        total[1],
        total[0],
        total[-1],
        total.total(),
        f"{votes / total.total():.8f}",
        len(rates),
        f"{sum(rates) / len(rates):.8f}",
    )


def tables():
    dates = []
    for station in DIGESTS:
        entries = list(source(station))
        deltas = [(a.date() - d).days for a, b, d, _ in entries]
        outside = sum(not a.date() <= d <= b.date() for a, b, d, _ in entries)
        dates.append(
            (station, len(entries), sum(d != 0 for d in deltas), outside, min(deltas), max(deltas))
        )
    yield (
        "station_dates",
        ("station", "timed", "conflicts", "outside_window", "min_days", "max_days"),
        dates,
    )
    with (HERE / "crosswalk.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    pairs, days = [], []
    results = [compare(station, rows, pairs, days) for station in ("14", "16")]
    yield (
        "duration",
        ("station", "wins", "ties", "losses", "eligible", "score", "days", "daily_score"),
        results,
    )
    yield "duration_pairs", ("station", "old", "new", "wins", "ties", "losses"), pairs
    yield "duration_days", ("station", "date", "windows", "wins", "ties", "losses", "score"), days


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    digest = hashlib.sha256((HERE / "duration.md").read_bytes()).hexdigest()
    if digest != "68d84904d613081a42f6594c6eda2d4b621937ce987cffb76476ee7a19bdf54b":
        raise ValueError("Check duration protocol")
    for name, header, data in tables():
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows([header, *data])
        path = HERE / f"{name}.csv"
        if args.check:
            if path.read_text() != buf.getvalue():
                raise ValueError(f"Mismatch in {name}")
        else:
            path.write_text(buf.getvalue())
        if name in {"station_dates", "duration"}:
            print(buf.getvalue().strip())
