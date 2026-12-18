"""Show the paired sampling errors for both newly measured offsets."""

import csv
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, GRID, INK, OUT, dot, label, rule


def draw():
    with (HERE / "sampling.csv").open() as fp:
        rows = [r for r in csv.DictReader(fp) if abs(int(r["offset_d"])) == 1 and r["p50"]]
    rows.sort(key=lambda r: (r["utc"], int(r["offset_d"])))
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="925" viewBox="0 0 1360 925" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Ten minutes of the Apollo 15 seismometer, two ways</title>',
            '<desc id="description">Dividing ten minutes into 60 short samples beat a continuous ten minutes in all 147 windows after taking median errors across available start positions.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(60, 55, "APOLLO 15     /     1971–77     /     SIX HOURS OF LUNAR NIGHT", 19, CYAN, True)
    label(58, 118, "Ten minutes of the Moon, two ways", 50, INK, True)
    label(
        60,
        163,
        "Both schedules use 60 ten-second blocks to estimate the full six-hour median.",
        25,
        FAINT,
    )
    left, right = 485, 1280
    for y in (237, 302):
        rule(left, y, right, y, GRID, 3)
    label(60, 244, "Ten consecutive minutes", 23, GOLD, True)
    label(60, 309, "Ten seconds every six minutes", 23, CYAN, True)
    rule(left + (right - left) * 16 / 36, 237, left + (right - left) * 17 / 36, 237, GOLD, 21)
    for i in range(60):
        x = left + (right - left) * (i + 16 / 36) / 60
        rule(x, 291, x, 313, CYAN, 2)
    for i in range(7):
        label(left + (right - left) * i / 6, 348, f"{i} h", 18, FAINT, align="middle")
    label(60, 421, "Error in each of 147 windows", 28, INK, True)
    label(1290, 421, "Median absolute log error across paired schedules", 20, FAINT, align="end")
    for j in range(6):
        y = 735 - j * 53
        rule(104, y, 1280, y)
        label(83, y + 6, f"{j * 0.03:.2f}", 17, FAINT, align="end")
    for j, r in enumerate(rows):
        x = 108 + 1168 * j / (len(rows) - 1)
        if j == 0 or rows[j - 1]["utc"][:4] != r["utc"][:4]:
            label(x, 770, r["utc"][:4], 19, FAINT)
        a, b = [735 - 53 * float(r[key]) / 0.03 for key in ("contiguous50", "spread50")]
        rule(x, a, x, b, GRID, 1.8)
        dot(x, a, 3.3, GOLD)
        dot(x, b, 3.3, CYAN)
    for x, key, name, col in [
        (60, "contiguous50", "Continuous", GOLD),
        (532, "spread50", "Distributed", CYAN),
    ]:
        m = median(float(r[key]) for r in rows)
        label(x, 838, f"{name} median    {m:.4f}", 24, col, True)
    label(
        60,
        887,
        "Distributed sampling won 4,533 of 5,173 individual comparisons. One was tied. Both schedules share the same data.",
        20,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "spacing.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
