"""Show the advance timing test and the change in the first lift's TV image."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule


def draw():
    with (HERE / "solo.csv").open() as fp:
        rows = [r for r in csv.DictReader(fp) if r["metric"] == "SP"]
    with (HERE / "bar_stages.csv").open() as fp:
        stages = [r for r in csv.DictReader(fp) if r["width"] == "7"]
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="894" viewBox="0 0 1360 894" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">The day before the core came free</title>',
            '<desc id="description">Ten-second windows centered on two recorded efforts have scores above the median of ten other radio calls. TV shows a bright bar shift upward during the first attempt.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(57, 53, "APOLLO 15     /     1 AUGUST 1971     /     SECOND MOONWALK", 19, CYAN, True)
    label(54, 118, "The day before the core came free", 51, INK, True)
    label(
        57,
        166,
        "The commander tried alone. The journal marks two moments of exertion, 18 seconds apart.",
        25,
        FAINT,
    )
    label(57, 231, "Seismic change in ten seconds centered on each time", 22, INK, True)
    dot(871, 224, 7, GOLD)
    label(887, 231, "Exertion", 20, GOLD, True)
    dot(1040, 224, 5, FAINT)
    label(1056, 231, "Other radio calls", 20, FAINT)
    for count in (0, 30, 60, 90, 120):
        y = 555 - 2.2 * count
        rule(90, y, 1290, y)
        label(76, y + 6, count, 18, FAINT, align="end")
    points = []
    for i, r in enumerate(rows):
        x = 90 + 1200 * i / 90
        y = 555 - 2.2 * float(r["score"])
        points.append(f"{x:.2f},{y:.2f}")
        if i % 15 == 0:
            label(x, 587, r["center_utc"], 18, FAINT, align="middle")
        if r["label"] == "lift":
            rule(x, 298, x, y - 14, GOLD, 1.8, "4 5")
            label(x, 282, r["center_utc"], 20, GOLD, True, "middle")
    OUT.append(
        f'<polyline points="{" ".join(points)}" fill="none" stroke="{CYAN}" stroke-width="3" stroke-linejoin="round"/>'
    )
    for i, r in enumerate(rows):
        if r["label"]:
            x, y = map(float, points[i].split(","))
            lift = r["label"] == "lift"
            dot(x, y, 10 if lift else 6, BG)
            dot(x, y, 8 if lift else 4.5, GOLD if lift else FAINT)
    label(
        58,
        636,
        "Short-period channel in digital counts    /    UTC    /    The overlapping windows include other activity.",
        19,
        FAINT,
    )
    rule(57, 668, 1300, 668)
    label(57, 713, "A separate check on the first effort", 26, INK, True)
    label(57, 755, "The TV image shows a bright bar between the boots", 20, FAINT)
    label(57, 785, "moving up relative to two patches of nearby ground.", 20, FAINT)
    for i, r in enumerate(stages):
        x = 738 + 216 * i
        y = 801 - (128 - float(r["corrected_row"])) * 12
        rule(x - 69, y, x + 69, y, GOLD, 6)
        label(x, y - 17, f"{128 - float(r['corrected_row']):g} px", 20, GOLD, True, "middle")
        label(x, 845, r["start"] + "–" + r["end"] + " s", 19, FAINT, align="middle")
    label(57, 845, "Movie time, seconds from the start of clip 1482841", 18, FAINT)
    OUT.append("</svg>")
    (HERE / "solo.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
