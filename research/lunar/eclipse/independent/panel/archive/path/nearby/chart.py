"""Show the original clock minutes at two scales without fitting a time shift."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, GRID, INK, OUT, RED, label, rule

LEFT, WIDTH = 100, 1190


def bars(rows, base, height, ticks):
    dx = WIDTH / len(rows)
    for count in (0, 30, 60, 90):
        top = base - height * count / 90
        rule(LEFT, top, LEFT + WIDTH, top)
        label(LEFT - 16, top + 6, count, 18, FAINT, align="end")
    for j, r in enumerate(rows):
        x = LEFT + dx * (j + 0.5)
        if r["start_utc"][:5] in ticks:
            label(x, base + 30, r["start_utc"][:5], 19, FAINT, align="middle")
        if not r["median"]:
            rule(x, base - 5, x, base + 5, RED, 3)
            continue
        top = base - height * float(r["median"]) / 90
        selected = int(r["rank"]) <= 3
        rule(x, base, x, top, GOLD if selected else CYAN, dx * 0.8)
        if selected and dx > 10:
            label(x, top - 12, "#" + r["rank"], 23, GOLD, True, "middle")


def draw():
    with (HERE / "motion_minutes.csv").open() as fp:
        rows = [r for r in csv.DictReader(fp) if r["measure"] == "xyz" and r["coverage"] == "0.9"]
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="950" viewBox="0 0 1360 950" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Three radio calls during the three highest seismic minutes</title>',
            '<desc id="description">Among 320 usable minutes, change in seismic counts was highest at 17:10, second at 17:08 and third at 17:28. Only the first station check also showed a loss of light.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(
        60,
        55,
        "APOLLO 15     /     1 AUGUST 1971     /     SECOND MOONWALK     /     UTC",
        19,
        CYAN,
        True,
    )
    label(58, 119, "Three radio calls in the three strongest minutes", 48, INK, True)
    label(60, 162, "Median change per frame on three seismic channels, in digital counts", 25, FAINT)
    x = LEFT + WIDTH * 260 / 321
    OUT.append(f'<rect x="{x:.2f}" y="202" width="{WIDTH * 28 / 321:.2f}" height="182" fill="{GRID}"/>')
    bars(rows, 384, 182, ["12:45", "13:30", "14:15", "15:00", "15:45", "16:30", "17:15", "18:00"])
    label(LEFT + WIDTH * 35.5 / 321, 352, "13:20 omitted", 17, RED, align="middle")
    label(60, 483, "Inside the shaded interval", 30, INK, True)
    label(1290, 483, "Rank among 320 usable minutes", 20, FAINT, align="end")
    bars(
        rows[260:288],
        737,
        189,
        ["17:05", "17:08", "17:10", "17:14", "17:18", "17:22", "17:25", "17:28", "17:32"],
    )
    for x, rank, call in [
        (65, "2    17:08:31", "Heading to the magnetometer"),
        (510, "1    17:10:43", "Question about the level"),
        (948, "3    17:28:30", "Back at the station"),
    ]:
        label(x, 830, "#" + rank, 24, GOLD, True)
        label(x, 862, call, 23, INK)
    rule(60, 890, 1300, 890)
    label(
        60,
        925,
        "The crew and drill were both active. The readings cannot identify individual footsteps or the source of a shadow.",
        21,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "motion.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
