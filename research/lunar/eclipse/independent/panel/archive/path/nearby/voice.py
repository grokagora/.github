# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Repeat the core comparison using the mission's technical voice transcript."""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from motion import HERE, stamp, table
from pause import scan
from pulls_check import BEGIN, A, B, compare, seismic

# PDF pp. 996–1001. Numbers are MMSS within GET hour 164. Only crew starts.
TAG = """
0936 0937 0938 0943 0951 0958 1020 1029 1030 1032 1040 1046 1048
1051 1054 1116 1118 1150 1153 1205 1226 1251 1258 1259 1300
1317 1322 1325 1330 1331 1334 1341 1343 1344 1355 1357 1358 1423 1426 1440 1452
1453 1519 1522 1523 1526 1528 1532 1536 1537 1546 1548 1549 1553 1554 1557 1558 1559 1605 1620 1621
1622 1632 1633 1638 1645 1655 1702 1707 1708 1709 1722 1723 1726 1730 1732 1739 1740 1742 1743
1744 1749 1752
"""
COUNT = {
    "0936",
    "0938",
    "0951",
    "1344",
    "1358",
    "1537",
    "1549",
    "1559",
    "1605",
    "1709",
    "1723",
    "1752",
}
GROUND = "1015 1052 1143 1152 1202 1319 1432 1451 1642 1647"


def utc(code):
    return 9 * 3600 + 34 * 60 + int(code[:2]) * 60 + int(code[2:])


def main(archive, check):
    sys.path.insert(0, str(archive))
    with (archive / "path" / "ignitions.csv").open() as fp:
        source = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    t, metrics = seismic(source)
    codes = [
        (page, code) for page, line in enumerate(TAG.strip().splitlines(), 996) for code in line.split()
    ]
    raw = [code for page, code in codes]
    times = np.array([utc(code) for code in raw])
    labels = np.array([code in COUNT for code in raw])
    all_starts = np.sort([*times, *map(utc, GROUND.split()), B])
    until = all_starts[np.searchsorted(all_starts, times, side="right")] - times
    detail = [
        [page, f"164:{code[:2]}:{code[2:]}", stamp(s), int(label), d]
        for (page, code), s, label, d in zip(codes, times, labels, until, strict=True)
    ]
    summary = []
    nearby = []
    for metric, values in metrics.items():
        for width in [10, 5, 15]:
            score, _ = scan(t, values, np.arange(BEGIN, B + 4), width, 0.8)
            if not np.all(np.isfinite(score)):
                raise ValueError("Check coverage")
            kept = []
            for i, s in enumerate(times):
                if not kept or s - times[kept[-1]] >= width:
                    kept.append(i)
            for name, ids in [
                ("all", np.arange(len(times))),
                ("spaced", kept),
                ("gap3", until >= 3),
                ("omit_first", times > utc("0938")),
            ]:
                summary.append([metric, width, name, *compare(times[ids], labels[ids], score, A, B)])
            grid = np.arange(BEGIN, B)
            prev, _ = scan(t, values, grid - width, width, 0.8)
            after, _ = scan(t, values, grid + width, width, 0.8)
            local = score[: len(grid)] - (prev + after) / 2
            if not np.all(np.isfinite(local[A - BEGIN :])):
                raise ValueError("Check flank coverage")
            at = compare(times, labels, local, A, B)
            hits = (local[times[labels] - BEGIN] > 0).sum()
            nearby.append([metric, width, hits, *at])
            if width == 10:
                for row, s in zip(detail, times):
                    row.append(round(score[s - BEGIN], 3))
    table(
        nearby,
        "voice_flanks.csv",
        "metric seconds positive counts others median_count median_other fraction equal_or_better shifts best_shift",
        check,
    )
    table(detail, "voice.csv", "pdf_page get utc counting next_s sp lp", check)
    table(
        summary,
        "voice_ranks.csv",
        "metric seconds rule counts others median_count median_other fraction equal_or_better shifts best_shift",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.archive.resolve(), args.check)
