"""Plot the technical transcript timestamps on the short-period trace."""

import csv
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule


def draw():
    with (HERE / "core.csv").open() as fp:
        series = list(csv.DictReader(fp))
    with (HERE / "voice.csv").open() as fp:
        calls = list(csv.DictReader(fp))
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="856" viewBox="0 0 1360 856" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">The struggle to free a lunar core</title>',
            '<desc id="description">Ten minutes of Apollo 15 seismic motion. Twelve counting calls accompany larger typical changes than the other 71 crew calls. The highest score begins at 09:47:44 UTC.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(57, 56, "APOLLO 15     /     2 AUGUST 1971     /     THIRD MOONWALK", 19, CYAN, True)
    label(54, 125, "One, two, three. Pull.", 61, INK, True)
    label(
        57,
        172,
        "A lunar seismometer picked up motion as the crew worked to free a stuck drill core.",
        27,
        FAINT,
    )
    label(57, 236, "Short-period seismic change over the next 10 seconds", 22, INK, True)
    dot(929, 229, 7, GOLD)
    label(946, 236, "Counting", 20, GOLD, True)
    dot(1091, 229, 5, FAINT)
    label(1107, 236, "Other crew calls", 20, FAINT)
    coords = {}
    for v in [0, 30, 60, 90, 120]:
        y = 574 - 2.25 * v
        rule(90, y, 1290, y)
        label(76, y + 7, v, 18, FAINT, align="end")
    points = []
    for j, row in enumerate(series):
        x, y = 90 + 2 * j, 574 - 2.25 * float(row["forward_10s"])
        coords[row["utc"]] = x, y
        points.append(f"{x},{y:.2f}")
    for m in range(11):
        x = 90 + 120 * m
        label(x, 605, f"09:{43 + m:02d}", 18, FAINT, align="middle")
        rule(x, 574, x, 581, FAINT)
    OUT.append(
        f'<polyline points="{" ".join(points)}" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linejoin="round"/>'
    )
    for r in sorted(calls, key=lambda r: r["counting"]):
        x, y = coords[r["utc"]]
        counting = r["counting"] == "1"
        dot(x, y, 9 if counting else 5.5, BG)
        dot(x, y, 7 if counting else 4, GOLD if counting else FAINT)
    x, y = coords["09:47:44"]
    rule(x, y - 13, x, 280, GOLD, 2)
    label(x, 271, "09:47:44 UTC", 19, GOLD, True, "middle")
    label(
        90,
        646,
        "UTC    /    Listen at 32× speed. The highest ten-second score starts 8.88 seconds into playback.",
        20,
        FAINT,
    )
    rule(57, 677, 1300, 677)
    for left, flag, title, color in [
        (57, "1", "12 counting calls", GOLD),
        (471, "0", "71 other crew calls", INK),
    ]:
        label(left, 716, title, 21, color, True)
        score = median(float(r["sp"]) for r in calls if r["counting"] == flag)
        label(left, 773, f"{score:.1f}", 49, color, True)
        label(left + 116, 771, "median counts", 20, FAINT)
    label(887, 717, "The windows overlap.", 21, INK, True)
    label(887, 751, "Speech times identify the call,", 20, FAINT)
    label(887, 778, "with seconds of uncertainty.", 20, FAINT)
    label(
        57,
        827,
        "JAXA seismic tape 15.1.2    /    NASA technical air-to-ground transcript, pp. 1033–1038    /    Digital counts",
        18,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "core.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
