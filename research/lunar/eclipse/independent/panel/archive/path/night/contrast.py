"""Show changes in the annual fit as individual calendar years are omitted."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, GRID, INK, OUT, RED, dot, label, rule


def x(value):
    return 598 + 20 * float(value)


def draw():
    with (HERE / "transfer_calendar.csv").open() as fp:
        rows = {
            (r["station"], int(r["offset_d"])): r
            for r in csv.DictReader(fp)
            if r["span"] == "all" and r["outcome"] == "p50"
        }
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="860" viewBox="0 0 1360 860" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">February compared with August on 54 common lunar nights</title>',
            '<desc id="description">Apollo 15 has higher counts near February and Apollo 16 lower ones in simultaneous six-hour windows at three offsets. The difference shrinks at local midnights.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(57, 53, "APOLLO     /     1972–77     /     54 LUNAR NIGHTS", 19, CYAN, True)
    label(54, 118, "The same hours at three landing sites", 51, INK, True)
    label(
        57,
        166,
        "Fitted change in short-period fluctuations near February compared with August",
        26,
        FAINT,
    )
    for k in range(-15, 36, 5):
        rule(x(k), 239, x(k), 732, FAINT if k == 0 else GRID, 2 if k == 0 else 1)
        label(x(k), 222, (f"{k:+}%" if k else "0"), 19, FAINT, align="middle")
    for j, (site, name, color) in enumerate(
        [
            ("S14", "Apollo 14", FAINT),
            ("S15", "Apollo 15", CYAN),
            ("S16", "Apollo 16", RED),
            ("S15/S16", "15 / 16 ratio", GOLD),
        ]
    ):
        base = 296 + 126 * j
        label(56, base - 3, name, 24, color, True)
        center = float(rows[site, 0]["contrast_pct"])
        label(56, base + 29, f"{center:+.1f}%", 25, INK, True)
        for k, tag in zip((-1, 0, 1), ("−24 h", "0 h", "+24 h"), strict=True):
            r = rows[site, k]
            yy = base + k * 33
            label(257, yy + 6, tag, 17, INK if not k else FAINT, not k, "end")
            rule(x(r["omit_year_min_pct"]), yy, x(r["omit_year_max_pct"]), yy, color, 4 if not k else 2)
            dot(x(r["contrast_pct"]), yy, 8 if not k else 5, color)
        if j < 3:
            rule(58, base + 63, 1298, base + 63)
    label(
        57,
        782,
        "Dots use all 54 nights. Bars show the range after dropping one calendar year at a time.",
        21,
        INK,
    )
    label(
        57,
        821,
        "0 h is midnight at Apollo 15. All stations use the same six hours of UTC. The fits use digital counts.",
        19,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "contrast.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
