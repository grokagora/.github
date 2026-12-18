"""Plot the twelve counting calls against the largest later ten-second measurement."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule


def draw():
    with (HERE / "threshold.csv").open() as fp:
        calls = [
            r for r in csv.DictReader(fp) if (r["trim"], r["width"], r["role"]) == ("0", "10", "count")
        ]
    with (HERE / "edges.csv").open() as fp:
        limit = next(
            float(r["max_sp"])
            for r in csv.DictReader(fp)
            if (r["job"], r["width"], r["trim"], r["shift"]) == ("full", "10", "0", "0")
        )
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1120" viewBox="0 0 1600 1120" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Apollo 15 and the stuck drill core</title>',
            '<desc id="description">Six of twelve counting calls had more short-period seismic motion over ten seconds than any ten seconds during the following 18 minutes 45 seconds. The record includes crew movement.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(72, 73, "APOLLO 15     /     HADLEY     /     2 AUGUST 1971", 26, CYAN, True)
    label(1528, 73, "GROKAGORA", 26, FAINT, True, "end")
    rule(72, 105, 1528, 105)
    label(66, 206, "“It’s a two-man job.”", 89, INK, True)
    label(72, 273, "The crew counted together to pull a stuck drill core out of the Moon.", 41, INK)
    label(72, 333, "The seismometer recorded the struggle. Boot pressure may be part of it.", 41, INK)
    label(72, 435, "Shaking over 10 seconds starting at each counting call", 32, FAINT, True)

    def height(score):
        return 837 - 2.95 * score

    for v in (0, 30, 60, 90, 120):
        y = height(v)
        if v != 90:
            rule(137, y, 1527, y)
        label(115, y + 8, v, 25, FAINT, align="end")
    for j, row in enumerate(calls):
        x = 195 + 116 * j
        score = float(row["score"])
        tint = GOLD if score > limit else "#466578"
        rule(x, 837, x, height(score), tint, 65)
        label(x, 813, round(score), 27, BG if score > limit else INK, True, "middle")
        label(x, 881, row["utc"][3:], 26, FAINT, align="middle")
    y = height(limit)
    rule(133, y, 1527, y, BG, 7)
    rule(133, y, 1527, y, CYAN, 4, "9 7")
    label(
        135, 925, "Call times in UTC, starting at 09:43:36. Some 10-second windows overlap.", 25, FAINT
    )
    dot(85, 985, 11, GOLD)
    label(
        114,
        996,
        "Six exceeded every 10-second reading in the 18 min 45 s after recovery.",
        36,
        INK,
        True,
    )
    rule(74, 1052, 104, 1052, CYAN, 5)
    label(115, 1061, f"Later maximum  {limit:.1f}", 27, CYAN, True)
    label(
        1528,
        1061,
        "Short-period change in digital counts   /   JAXA PSE  ·  NASA crew transcript",
        24,
        FAINT,
        align="end",
    )
    OUT.append("</svg>")
    (HERE / "counts.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
