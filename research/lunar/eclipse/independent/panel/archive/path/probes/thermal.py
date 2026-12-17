"""Count paired sensor steps and AX2 increases that survive dropping a sample."""

import argparse
import csv
import itertools
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def screen(source, hits):
    import shield_raw

    tape = shield_raw.fetch(source)
    year = int(source.get("begin", "1971")[:4])
    samples = sorted(
        shield_raw.decode(
            tape,
            15,
            year,
            datetime(year, 1, 1),
            datetime(year + 1, 1, 1),
            {27: "AT1", 30: "AX2"},
            Counter(),
        )
    )
    plate = [(t, v) for t, ch, _, v in samples if ch == 30]
    pairs = [
        (t, x, u, y)
        for (t, i, _, x), (u, j, _, y) in itertools.pairwise(samples)
        if i == 27 and j == 30 and 1.80 < (u - t).total_seconds() < 1.83
    ]
    steps = Counter()
    for (t, a, _, b), (u, c, v, d) in itertools.pairwise(pairs):
        if 53 <= (u - t).total_seconds() <= 56:
            steps["valid"] += 1
            steps["down"] += c - a <= -2
            steps["up"] += d - b >= 2
            steps["both"] += c - a <= -2 and d - b >= 2
            if c - a <= -2 or d - b >= 2:
                hits.append(
                    [
                        tape.name,
                        "paired",
                        u.isoformat(timespec="milliseconds"),
                        c - a,
                        v.isoformat(timespec="milliseconds"),
                        d - b,
                    ]
                )
    skipped = Counter()
    for (t, a), (u, b) in zip(plate, plate[2:]):
        if 107 <= (u - t).total_seconds() <= 111:
            skipped[b - a] += 1
            if b - a >= 2:
                hits.append(
                    [
                        tape.name,
                        "skip",
                        t.isoformat(timespec="milliseconds"),
                        a,
                        u.isoformat(timespec="milliseconds"),
                        b,
                    ]
                )
    return [
        tape.name,
        steps["valid"],
        steps["down"],
        steps["up"],
        steps["both"],
        sum(skipped.values()),
        skipped[-1],
        skipped[0],
        skipped[1],
        sum(count for delta, count in skipped.items() if delta >= 2),
    ]


def save(name, header, rows):
    with (HERE / name).open("w") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", type=Path, default=HERE.parent)
    root = parser.parse_args().path.resolve()
    sys.path.insert(0, str(root.parents[2]))
    with (root.parent / "stations.csv").open() as fp:
        first = next(r for r in csv.DictReader(fp) if r["file"] == "p15s/pse.a15.1.1")
    with (root / "fresh.csv").open() as fp:
        late = [r for r in csv.DictReader(fp) if r["site"] == "15"]
    hits = []
    results = [screen(r, hits) for r in [first, *late]]
    totals = [sum(col) for col in list(zip(*results[1:]))[1:]]
    results.append(["controls", *totals])
    save("thermal.csv", "tape pairs down_at1 up_ax2 both skip_pairs minus1 same plus1 ge2", results)
    save("thermal_hits.csv", "tape event utc1 value1 utc2 value2", hits)


if __name__ == "__main__":
    main()
