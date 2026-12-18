"""Show the signal in each short block around the four sensor heater commands."""

import csv
import sys
from datetime import datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule


def seconds(utc):
    return (datetime.fromisoformat(utc) - datetime(1977, 9, 16, 14)).total_seconds()


def draw():
    with (HERE / "cold_short.csv").open() as fp:
        data = [r for r in csv.DictReader(fp) if 0 < int(r["jump"]) <= 8]
    with (HERE / "cold_commands.csv").open() as fp:
        edges = [seconds(r["utc"]) for r in csv.DictReader(fp) if r["octal"] == "076"]
    start, end = edges[0] - 600, edges[-1] + 600

    def x(s):
        return 113 + 1180 * (s - start) / (end - start)

    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="850" viewBox="0 0 1360 850" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Four commands to a heater on the Moon</title>',
            '<desc id="description">During the Apollo 16 cold test, a narrow signal dropped when operators switched the seismometer heater off. It rose as they forced it on. The second switch off and return to automatic show smaller changes in the same directions.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(57, 53, "APOLLO 16     /     16 SEPTEMBER 1977     /     DESCARTES HIGHLANDS", 19, CYAN, True)
    label(54, 118, "Four commands to a heater on the Moon", 50, INK, True)
    label(
        57,
        164,
        "The central station was cold. Engineers cycled the heater on the seismometer itself.",
        25,
        FAINT,
    )
    label(57, 226, "Share of recorded power near 5.8 Hz", 23, INK, True)
    dot(812, 218, 5, FAINT)
    label(827, 225, "9.66 seconds", 19, FAINT)
    rule(1030, 218, 1070, 218, GOLD, 4)
    label(1082, 225, "Median in each mode", 19, GOLD)
    for pct in range(0, 81, 20):
        y = 622 - 3.65 * pct
        label(95, y + 6, f"{pct}%", 18, FAINT, align="end")
        rule(113, y, 1293, y)
    for t in edges:
        rule(x(t), 258, x(t), 622, FAINT, 1.3, "6 6")
    for r in data:
        dot(x(seconds(r["utc"]) + 256 / 53), 622 - 365 * float(r["frac"]), 3.8, FAINT)
    bounds = [start, *edges, end]
    for i, mode in enumerate(["Automatic", "Off", "On", "Off", "Automatic"]):
        left, right = x(bounds[i]), x(bounds[i + 1])
        mid = (left + right) / 2
        share = median(float(r["frac"]) for r in data if int(r["commands"]) == i)
        y = 622 - 365 * share
        rule(left + 2, y, right - 2, y, GOLD, 4)
        label(mid, 275, mode, 19, INK, True, "middle")
        label(mid, 305, f"{100 * share:.1f}%", 18, GOLD, True, "middle")
    for minute in range(9, 33, 3):
        label(x(minute * 60), 656, f"14:{minute:02d}", 18, FAINT, align="middle")
    label(1293, 656, "UTC", 17, FAINT, align="end")
    rule(57, 690, 1300, 690)
    label(57, 735, "What changed?", 23, CYAN, True)
    label(
        57,
        772,
        "The share near 5.8 Hz fell during both off periods. The overall size of the fluctuations changed little.",
        22,
        INK,
    )
    label(
        57,
        810,
        "One brief experiment. Command times come from the telemetry. The two off periods use different settings.",
        19,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "heater.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
