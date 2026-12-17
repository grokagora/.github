"""Plot the measured field and separate solar samples on one UTC scale."""

import csv
from datetime import datetime
from math import hypot
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
T0 = datetime(1971, 8, 1, 17, 8)
INK, FAINT, CYAN, GOLD = "#fcf7e9", "#b9cad7", "#68e6d3", "#ffcb6b"
BG, GRID, RED = "#101d29", "#324452", "#ff9282"
OUT = []


def label(x, y, msg, size=20, color=INK, bold=False, align="start"):
    OUT.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" '
               f'font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(str(msg))}</text>')


def rule(x, y, x2, y2, color=GRID, width=1, dash="none"):
    OUT.append(f'<path d="M{x:.2f} {y:.2f} L{x2:.2f} {y2:.2f}" stroke="{color}" '
               f'stroke-width="{width}" stroke-dasharray="{dash}"/>')


def dot(x, y, r, color):
    OUT.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{color}"/>')


def position(seconds):
    return 156 + seconds * 4.86


def rows(file):
    with (HERE / file).open() as fp:
        for row in csv.DictReader(fp):
            s = (datetime.fromisoformat(row["utc"])-T0).total_seconds()
            if 0 <= s <= 240:
                yield position(s), row


def field():
    label(51, 267, "Magnetic field", 24, CYAN, True)
    label(235, 267, "Magnitude in nanoteslas", 19, FAINT)
    points, gap = [], []
    for x, row in rows("magnetic.csv"):
        if not row["x_nt"]:
            gap.append(x)
            continue
        b = hypot(*(float(row[f"{a}_nt"]) for a in "xyz"))
        points.append((b, x))
    y0 = 521
    OUT.append(f'<rect x="{min(gap):.2f}" y="286" width="{max(gap)-min(gap):.2f}" height="235" fill="#263643"/>')
    for b in range(0, 51, 10):
        y = y0 - 4.34*b
        label(134, y+6, b, 18, FAINT, align="end")
        rule(156, y, position(240), y)
    for b, x in points:
        dot(x, y0-4.34*b, 2.4, CYAN)
    peak, x = max(points)
    dot(x, y0-4.34*peak, 6, INK)
    label(x+48, 304, f"{peak:.2f} nT   ·   Highest recorded that day", 21, INK, True)
    gap_x = (min(gap) + max(gap))/2
    label(gap_x, 369, "32 seconds", 19, INK, True, "middle")
    label(gap_x, 392, "missing", 19, INK, False, "middle")
    x = position(93.831)
    rule(x, 317, x, y0, RED, 2, "6 5")
    label(x+85, 349, "Range command", 18, RED)
    label(x+85, 371, "17:09:33.8", 18, RED)


def cells():
    label(51, 573, "Solar cells", 24, GOLD, True)
    label(200, 573, "Raw counts, sampled one at a time", 19, FAINT)
    data = list(rows("../traverse/hadley.csv"))
    for i, channel in enumerate(["AX4", "AX5", "AX6"]):
        y = 657 + i*82
        label(51, y-15, f"Cell {i+1}", 21, INK, True)
        rule(156, y, position(240), y)
        for x, row in data:
            if row["cell"] != channel:
                continue
            n = int(row["count"])
            h = y-0.93*n
            if n <= 1:
                dot(x, h, 17, GOLD)
                label(x, h+7, n, 22, BG, True, "middle")
            else:
                rule(x, h, x, y, "#957b4c", 2)
                dot(x, h, 6, GOLD)
                label(x, h-12, n, 18, INK, False, "middle")


def draw():
    OUT.extend([('<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="996" viewBox="0 0 1400 996" '
                'font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">'),
                '<title id="title">Four minutes on Apollo 15</title>',
                ('<desc id="description">A magnetic excursion followed the approach call. About 72 seconds '
                'after its largest recorded value the first of two solar cells went nearly dark, '
                'bracketing a radio question about the station level.</desc>'),
                f'<rect width="1400" height="996" fill="{BG}"/>'])
    label(51, 49, "APOLLO 15     /     HADLEY     /     1 AUGUST 1971", 20, CYAN, True)
    label(1349, 49, "GROKAGORA     /     LUNAR ARCHIVE", 18, FAINT, True, "end")
    label(49, 108, "Did a moonwalker cast this shadow?", 51, INK, True)
    label(51, 149, "Two radio calls from the pilot line up with readings from two instruments.", 26, FAINT)
    rule(51, 172, 1349, 172)
    for sec in range(0, 241, 30):
        x = position(sec)
        rule(x, 286, x, 521)
        rule(x, 592, x, 821)
        label(x, 864, f"17:{8+sec//60:02}:{sec%60:02}", 18, FAINT, align="middle")
    label(51, 864, "UTC", 18, FAINT, True)
    for s, msg in [(31, "17:08:31   Approaching the magnetometer"), (163, "17:10:43   Asking about the bubble level")]:
        x = position(s)
        label(x, 212, msg, 21, INK, True, "middle")
        dot(x, 229, 5, INK)
        rule(x, 229, x, 243, "#90a8bd", 1.5, "4 6")
        rule(x, 286, x, 521, "#90a8bd", 1.5, "4 6")
        rule(x, 592, x, 821, "#90a8bd", 1.5, "4 6")
    field()
    cells()
    rule(51, 893, 1349, 893)
    label(51, 933, "The largest recorded magnetic reading came 72 seconds before the first low solar reading.", 24, INK, True)
    label(51, 968, "The timing fits a visit. The instruments cannot distinguish a suit or backpack from other moving gear.", 22, FAINT)
    OUT.append("</svg>")
    (HERE / "route.svg").write_text("\n".join(OUT)+"\n")


if __name__ == "__main__":
    draw()
