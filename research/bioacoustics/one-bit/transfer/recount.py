"""Recount Antarctic marks directly from each source table and file-level selections."""

import csv
import tarfile
import zipfile
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from io import TextIOWrapper
from math import comb
from pathlib import Path

import numpy as np

CLIP = 5_000_000
STEP = timedelta(microseconds=1)
LABELS = {"bp20", "bp20plus"}
BUDGETS = (5, 10, 20)
RULES = (
    "bits",
    "down",
    "up",
    "single",
    "energy",
    "local",
    "flanks",
    "power",
    "delay",
    "filtered",
    "sign",
    "density",
    "welch",
    "scrambled",
)


def parse(stream, relative):
    marks = defaultdict(list)
    for row in csv.DictReader(TextIOWrapper(stream)):
        if relative:
            tag = row["label"]
            name = Path(row["file"]).stem
            endpoints = [Decimal(row[k]) * 1_000_000 for k in ("start_s", "end_s")]
            assert all(int(x) == x for x in endpoints)
            begin, end = map(int, endpoints)
        else:
            tag = row["annotation"]
            name = Path(row["filename"]).stem
            anchor = datetime.strptime(name, "%Y-%m-%dT%H-%M-%S_%f")
            begin, end = [
                (datetime.fromisoformat(row[k]) - anchor) // STEP
                for k in ("start_datetime", "end_datetime")
            ]
        if tag in LABELS:
            marks[name].append((begin, end))
    return marks


def sources(args):
    for filename in ("train-00.tar", "train-01.tar"):
        with tarfile.open(args.primary / filename) as arc:
            for obj in arc:
                if obj.name.startswith("train/annotations/") and obj.name.endswith(
                    ".csv"
                ):
                    yield Path(obj.name).stem, parse(arc.extractfile(obj), True)
    with zipfile.ZipFile(args.extra) as arc:
        for site in ("ballenyislands2015", "elephantisland2013", "elephantisland2014"):
            (path,) = [
                name
                for name in arc.namelist()
                if name.endswith("/annotations/" + site + ".csv")
            ]
            yield site, parse(arc.open(path), False)


def audit(folder, marks):
    with (folder / "files.csv").open() as stream:
        files = [
            (r["file"], int(r["clips"]), int(r["samples"]))
            for r in csv.DictReader(stream)
        ]
    assert set(marks) <= {file for file, _, _ in files}
    counts = Counter()
    dates = set()
    measures = defaultdict(Counter)
    expect = defaultdict(Fraction)
    cursor = 0
    with np.load(folder / "queues.npz") as masks:
        matrix = {
            pct: np.vstack([masks[f"{rule}_{pct}"] for rule in RULES])
            for pct in BUDGETS
        }
    for name, n, samples in files:
        valid = max(0, n - 12)
        selected = {pct: (valid * pct + 99) // 100 for pct in BUDGETS}
        for pct in BUDGETS:
            assert not matrix[pct][:, cursor : cursor + min(12, n)].any()
            assert np.all(matrix[pct][:, cursor : cursor + n].sum(1) == selected[pct])
            for rule in RULES:
                measures[rule, pct]["slots"] += selected[pct]
        counts["raw"] += len(marks[name])
        counts["duplicates"] += len(marks[name]) - len(set(marks[name]))
        unique = set()
        for start, stop in sorted(set(marks[name])):
            counts["out_of_bounds"] += int(start < 0 or stop > samples * 4000)
            if stop <= start:
                counts["invalid"] += 1
                continue
            left, right = max(12 * CLIP, start), min(n * CLIP, stop)
            if left >= right:
                counts["outside"] += 1
                continue
            if (left, right) in unique:
                counts["same_after_clamp"] += 1
            unique.add((left, right))
            dates.add(name[:10])
            counts["marks"] += 1
            i, j = left // CLIP, (right - 1) // CLIP
            center = (left + right) // (2 * CLIP)
            width = np.array(
                [
                    min((t + 1) * CLIP, right) - max(t * CLIP, left)
                    for t in range(i, j + 1)
                ]
            )
            assert width.sum() == right - left and width.min() > 0
            for pct, slots in selected.items():
                total = comb(valid, j - i + 1)
                miss = comb(valid - slots, j - i + 1)
                expect[pct] += Fraction(total - miss, total)
                covered = matrix[pct][:, cursor + i : cursor + j + 1] @ width
                mid = matrix[pct][:, cursor + center]
                for index, rule in enumerate(RULES):
                    value = int(covered[index])
                    stat = measures[rule, pct]
                    stat["any"] += int(value > 0)
                    stat["half"] += int(2 * value >= right - left)
                    stat["center"] += int(mid[index])
                    stat["complete"] += int(value == right - left)
                    stat["both"] += int(value > 0 and covered[0] > 0)
        cursor += n
    assert cursor == matrix[10].shape[1]
    print(folder.name, dict(counts), "dates", len(dates), flush=True)
    return counts["marks"], len(dates), measures, expect


def main(args):
    book = {}
    for site, marks in sources(args):
        assert site not in book
        book[site] = audit(args.data / site, marks)
    assert len(book) == 11
    with args.output.open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        keys = ["slots", "any", "half", "center", "complete", "both"]
        writer.writerow(
            ["name", "method", "budget", "marks", "dates", *keys, "expected"]
        )
        locations = sorted({s[:-4] for s in book})
        assert len(locations) == 7
        for group in [*sorted(book), *locations]:
            members = [
                record for site, record in book.items() if group in (site, site[:-4])
            ]
            for pct in BUDGETS:
                expected = sum(d[pct] for _, _, _, d in members)
                n = sum(count for count, _, _, _ in members)
                days = sum(days for _, days, _, _ in members)
                for rule in RULES:
                    totals = [
                        sum(m[rule, pct][key] for _, _, m, _ in members) for key in keys
                    ]
                    writer.writerow(
                        [group, rule, pct, n, days, *totals, f"{float(expected):.12f}"]
                    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    for name in ("data", "primary", "extra", "output"):
        parser.add_argument(name, type=Path)
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main(parser.parse_args())
