"""Test lunar phase ranking on withheld labels before scoring unassigned events."""

import argparse
import csv
import hashlib
import io
import math
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent
DIGEST = "f95743b280692b81299b23fecf25979fb96a67f7717f85399fa859c0a0b9b93c"
PERIGEE = 27.554550
NODE = 27.212221


def extract(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("PDS catalog differs from the original release")
    source = csv.DictReader(io.StringIO(raw.decode("ascii")))
    channels = source.fieldnames[23:]
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(("event", "original", "updated", "cluster", "grade", "visible"))
    for row in source:
        event = f"19{row['Y']}-{row['JD']}-{row['S']}"
        visible = " ".join(channel for channel in channels if row[channel] == "1")
        writer.writerow((event, row["T1"], row["T2"], row["N2"], row["Grade"], visible))
    return buf.getvalue()


def days(event):
    stamp = datetime.strptime(event, "%Y-%j-%H%M")
    return (stamp - datetime(1969, 1, 1)).total_seconds() / 86400


def score(event, training, joint):
    t = days(event)
    total = 0.0
    for start in training:
        lag = t - start
        distance = math.remainder(lag, PERIGEE) ** 2
        if joint:
            distance += math.remainder(lag, NODE) ** 2
        total += math.exp(-distance / 2)
    return total / len(training)


def evaluate(ranked, target):
    positive = [s for s, row in ranked if row["cluster"] == target]
    negative = [s for s, row in ranked if row["cluster"] != target]
    wins = sum((p > n) + 0.5 * (p == n) for p in positive for n in negative)
    auc = wins / (len(positive) * len(negative))
    positions = [i for i, (_, r) in enumerate(ranked, 1) if r["cluster"] == target]
    cap = len(ranked) // 20
    return (len(ranked), len(positive), f"{auc:.4f}", positions[0], cap,
            sum(i <= cap for i in positions))


def analyze(rows):
    if len(rows) != 13057 or len({r["event"] for r in rows}) != len(rows):
        raise ValueError("Expected 13,057 distinct catalog start times")
    early = [r for r in rows if r["event"] < "1976" and r["updated"] == "A"
             and int(r["cluster"]) > 0]
    target = Counter(r["cluster"] for r in early).most_common(1)[0][0]
    training = [days(r["event"]) for r in early if r["cluster"] == target]
    late = [r for r in rows if r["event"] >= "1976"]
    test = [r for r in late if r["updated"] in {"A", "C"}]
    print(f"Cluster A{target} has {len(training)} of {len(early)} training events")

    def rank(events, joint):
        scored = [(score(r["event"], training, joint), r) for r in events]
        return sorted(scored, key=lambda pair: (-pair[0], pair[1]["event"]))

    metrics = [("method", "slice", "events", "positives", "auc", "first_hit", "budget", "hits")]
    for joint in (False, True):
        ranked = rank(test, joint)
        groups = {
            "all": ranked,
            "original_blank": [(s, r) for s, r in ranked if not r["original"]],
            "1976": [(s, r) for s, r in ranked if r["event"].startswith("1976")],
            "1977": [(s, r) for s, r in ranked if r["event"].startswith("1977")],
        }
        for group, subset in groups.items():
            metrics.append(("both" if joint else "perigee", group, *evaluate(subset, target)))

    pending = rank([r for r in late if not r["updated"]], True)
    print(f"{len(pending)} events with blank updated labels")
    review = [("rank", "event", "score", "grade", "visible")]
    for i, (value, row) in enumerate(pending[:3], 1):
        review.append((i, row["event"], f"{value:.8f}", row["grade"], row["visible"]))
    return {"metrics.csv": metrics, "review.csv": review}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    parser.add_argument("--source", type=Path, help="rebuild from the official PDS CSV")
    args = parser.parse_args()
    events = ROOT / "events.csv"
    if args.source:
        data = extract(args.source.read_bytes())
        if args.check:
            if data != events.read_text(encoding="utf-8"):
                raise SystemExit("Local catalog differs from NASA PDS")
        else:
            events.write_text(data, encoding="utf-8")
    with events.open(encoding="utf-8", newline="") as source:
        outputs = analyze(list(csv.DictReader(source)))
    for filename, rows in outputs.items():
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows)
        path = ROOT / filename
        if args.check:
            if path.read_text(encoding="utf-8") != buf.getvalue():
                raise SystemExit(f"Search differs from {filename}")
        else:
            path.write_text(buf.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
