"""Plot retained telemetry inside the magnetometer gap, leaving the field blank."""

import csv
from datetime import datetime
from math import hypot
from pathlib import Path

from plot import BG, CYAN, FAINT, GOLD, GRID, INK, OUT, RED, dot, label, rule

HERE = Path(__file__).parent
ORIGIN = datetime(1971, 8, 1, 17, 8, 45)


def read(file):
    with (HERE / file).open() as fp:
        return list(csv.DictReader(fp))


def x(t):
    return 102 + (datetime.fromisoformat(t) - ORIGIN).total_seconds() * 23


def draw():
    gap = max(read("interruptions.csv"), key=lambda r: float(r["separation_s"]))
    left, right = x(gap["last_valid"]), x(gap["next_valid"])
    frames = read("continued.csv")
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="856" viewBox="0 0 1360 856" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">The missing half minute on Apollo 15</title>',
            '<desc id="description">The magnetic data stop at 41.70 nanoteslas and resume at 50.53. A second tape preserves 53 consecutive frames from the station during the gap. The range command comes later.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(60, 55, "APOLLO 15     /     1 AUGUST 1971     /     UTC", 19, CYAN, True)
    label(58, 118, "The magnetic record stops. The radio keeps going.", 44, INK, True)
    label(60, 159, "At 17:08:31 the pilot told Houston he was approaching the magnetometer.", 24, FAINT)
    label(60, 216, "Magnetic field strength in nanoteslas", 21, INK, True)
    OUT.append(
        f'<rect x="{left:.1f}" y="243" width="{right - left:.1f}" height="375" fill="{GRID}" opacity=".42"/>'
    )
    for tick in (0, 10, 20, 30, 40, 50):
        y = 505 - 5 * tick
        rule(102, y, 1252, y)
        label(84, y + 6, tick, 17, FAINT, align="end")
    previous = None
    for r in read("magnetic.csv"):
        px = x(r["utc"])
        if not 102 <= px <= 1252:
            continue
        if not r["x_nt"]:
            previous = None
            continue
        py = 505 - 5 * hypot(*(float(r[k]) for k in ("x_nt", "y_nt", "z_nt")))
        if previous:
            rule(*previous, px, py, GOLD, 2.4)
        dot(px, py, 2.5, GOLD)
        previous = px, py
    for pos, value in ((left, 41.70), (right, 50.53)):
        dot(pos, 505 - 5 * value, 6.5, GOLD)
        label(pos - 8, 483 - 5 * value, f"{value:.2f}", 21, GOLD, True, "end")
    mid = (left + right) / 2
    label(mid, 349, "106 missing vectors", 33, INK, True, "middle")
    label(mid, 389, "32.30 seconds between measurements", 20, FAINT, align="middle")
    change = x("1971-08-01T17:09:33.831")
    rule(change, 201, change, 508, RED, 2, "6 5")
    label(change - 12, 193, "Range command", 18, RED, True, "end")
    label(60, 561, "Station telemetry", 21, INK, True)
    for r in frames:
        rule(x(r["utc"]), 581, x(r["utc"]), 614, CYAN, 6)
    label(mid, 651, "53 consecutive frames on the same receiver", 22, CYAN, True, "middle")
    for start in range(0, 51, 10):
        pos = 102 + start * 23
        label(
            pos, 704, f"17:{8 + (45 + start) // 60:02}:{(45 + start) % 60:02}", 18, FAINT, align="middle"
        )
        rule(pos, 669, pos, 677, FAINT, 1.5)
    rule(60, 745, 1300, 745)
    label(
        60,
        787,
        "The other nine long gaps that day each preserved at most one good station frame.",
        22,
        INK,
        True,
    )
    label(
        60,
        822,
        "The tapes cannot tell us why the magnetic readings are missing or how high the field reached.",
        21,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "continuity.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
