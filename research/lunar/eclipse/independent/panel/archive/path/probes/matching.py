"""Audit overlap in the initial sensor readings for Apollo 15 scan pairs."""

import argparse
import csv
import io
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLOTS = {27: "AT1", 30: "AX2", 26: "AX5", 41: "AX6", 42: "AT2", 84: "AX4"}
REF = (172, 244, 33, 44, 166, 48)
MATCHES = [
    "all",
    "at1_172",
    "ax2_240_253",
    "both_ranges",
    "pair_exact",
    "pair_pm1",
    "pair_pm3",
    "six_exact",
    "six_pm3",
    "at1_to169",
    "at1_172_to169",
]


def local(samples, t, slot):
    # AX4 belongs to the preceding scan if we take the closest sample.
    gap = (slot - 27 + 45) % 90 - 45
    expected = t + timedelta(seconds=gap * 32 / 53)
    err = timedelta(milliseconds=20)
    j = bisect_left(samples, (expected - err,))
    if j < len(samples) and samples[j][0] <= expected + err:
        return samples[j][1]


def steps(tape):
    import shield_raw as raw

    with tape.open("rb") as fp:
        year = raw.HEADER.unpack(fp.read(16))[4]
    samples = sorted(
        raw.decode(tape, 15, year, datetime(year, 1, 1), datetime(year + 1, 1, 1), SLOTS, Counter())
    )
    extra = defaultdict(list)
    for t, i, _, v in samples:
        extra[i].append((t, v))
    stream = (s for s in samples if s[1] in (27, 30))
    pairs = (
        (t, x, y)
        for (t, i, _, x), (u, j, _, y) in pairwise(stream)
        if i == 27 and j == 30 and 1.80 < (u - t).total_seconds() < 1.83
    )
    for (t, a, b), (u, c, d) in pairwise(pairs):
        if 53 <= (u - t).total_seconds() <= 56:
            yield t, a, b, u, c, d, extra


def results(group, tape, events):
    counts = defaultdict(Counter)
    for t, a, b, u, c, d, extra in steps(tape):
        radius = max(abs(a - REF[0]), abs(b - REF[1]))
        match = [
            True,
            a == 172,
            240 <= b <= 253,
            a == 172 and 240 <= b <= 253,
            radius == 0,
            radius <= 1,
            radius <= 3,
        ]
        values = [a, b]
        down, up = c - a <= -2, d - b >= 2
        event = radius == 0 or (down and up) or (a == 172 and c == 169)
        if radius <= 3 or event:
            values.extend(local(extra[k], t, k) for k in (26, 41, 42, 84))
        six = radius <= 3 and all(
            x is not None and abs(x - v) <= 3 for x, v in zip(values, REF, strict=True)
        )
        match.extend([tuple(values) == REF, six, c == 169, a == 172 and c == 169])
        if event:
            events.append(
                [
                    group,
                    tape.name,
                    t.isoformat(timespec="milliseconds"),
                    *values,
                    u.isoformat(timespec="milliseconds"),
                    c,
                    d,
                    int(down and up),
                ]
            )
        for label, ok in zip(MATCHES, match, strict=True):
            if ok:
                counts[label].update(steps=1, down=int(down), up=int(up), both=int(down and up))
    for label in MATCHES:
        yield [
            group,
            tape.name,
            label,
            *[counts[label][k] for k in ("steps", "down", "up", "both")],
        ]


def save(name, header, rows, check):
    fp = io.StringIO()
    writer = csv.writer(fp, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    path = HERE / name
    if check:
        if path.read_bytes() != fp.getvalue().encode():
            raise ValueError(f"{name} differs")
    else:
        path.write_text(fp.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    archive = args.archive.resolve()
    sys.path.insert(0, str(archive.parents[1]))
    import shield_raw as raw

    events, counts = [], []
    seen = set()
    for path in [archive / "stations.csv", archive / "path" / "fresh.csv"]:
        with path.open() as fp:
            sources = [r for r in csv.DictReader(fp) if r["site"] == "15"]
        for row in sources:
            tape = raw.fetch(row)
            if tape.name in seen:
                raise ValueError(f"duplicate {tape.name}")
            seen.add(tape.name)
            group = "deployment" if tape.name == "pse.a15.1.1" else path.stem
            counts.extend(results(group, tape, events))
    totals = []
    for group in ("deployment", "fresh", "stations", "other"):
        for label in MATCHES:
            subset = [
                r[3:]
                for r in counts
                if r[2] == label and (r[0] == group or (group == "other" and r[0] != "deployment"))
            ]
            totals.append(
                [group, "total", label, *map(sum, zip(*subset)), sum(r[0] > 0 for r in subset)]
            )
    save(
        "matching.csv",
        "source tape match steps down_at1 up_ax2 both tapes",
        totals + [[*r, int(r[3] > 0)] for r in counts],
        args.check,
    )
    save(
        "matching_events.csv",
        "source tape start_utc at1 ax2 ax5 ax6 at2 ax4 next_utc next_at1 next_ax2 both",
        events,
        args.check,
    )


if __name__ == "__main__":
    main()
