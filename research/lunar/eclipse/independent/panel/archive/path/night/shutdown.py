"""Show the automatic-control outage, thermometer recovery and comparison nights."""

import csv
import sys
from datetime import datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, RED, dot, label, rule

START = datetime(1974, 9, 11)


def read(name):
    with (HERE / name).open() as fp:
        return list(csv.DictReader(fp))


def x(utc):
    return 102 + (datetime.fromisoformat(utc) - START).total_seconds() / (11 * 86400) * 1155


def draw():
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="995" viewBox="0 0 1360 995" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">The Apollo 15 seismometer lost automatic thermal control</title>',
            '<desc id="description">In September 1974 the thermometer stayed at zero about 46 hours after the restart. Short-period fluctuations declined through the lunar night as they usually did.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(60, 52, "APOLLO 15     /     SEPTEMBER 1974     /     UTC", 19, CYAN, True)
    label(58, 115, "Still at zero 46 hours after the restart", 46, INK, True)
    label(
        60,
        159,
        "A stray command disabled automatic thermal control for 64 hours. Zero is the bottom of the readout range.",
        23,
        FAINT,
    )
    times = {r["milestone"]: x(r["al6_utc"]) for r in read("heater_times.csv")}
    left, right, positive = (times[k] for k in ("first_off", "auto_on", "first_positive"))
    for a, b, color in [(left, right, RED), (right, positive, GOLD)]:
        OUT.append(
            f'<rect x="{a:.1f}" y="232" width="{b - a:.1f}" height="375" fill="{color}" opacity="0.08"/>'
        )
    for pos, msg, col in [
        (left, "Off", RED),
        (right, "Restored", GOLD),
        (positive, "First positive reading", CYAN),
    ]:
        rule(pos, 225, pos, 607, col, 1.8, "5 5")
        label(pos, 214, msg, 19, col, True, "middle")
    for title, y, field, lo, hi, ticks, col in [
        ("Thermometer code", 264, "dl07", 0, 550, (0, 250, 500), GOLD),
        ("Short-period change in counts", 462, "clean_rms", 0.25, 1, (0.3, 0.6, 0.9), CYAN),
    ]:
        label(102, y - 35, title, 19, INK, True)
        for t in ticks:
            py = y + 134 * (hi - t) / (hi - lo)
            rule(102, py, 1257, py)
            label(83, py + 6, t, 18, FAINT, align="end")
        for r in read("heater_hours.csv"):
            dot(x(r["utc"]) + 2.19, y + 134 * (hi - float(r[field])) / (hi - lo), 2.6, col)
    for j in range(11):
        label(154.5 + 105 * j, 636, f"Sep {11 + j}", 18, FAINT, align="middle")
    rule(60, 665, 1300, 665)
    label(60, 712, "How unusual was the change during the outage?", 29, INK, True)
    label(
        60,
        749,
        "Each dot compares the middle 64 hours with equal spans on either side at the same point in a lunar night.",
        21,
        FAINT,
    )
    records = [r for r in read("recovery.csv") if r["window"] == "full"]
    (incident,) = [float(r["curve_pct"]) for r in records if r["utc"].startswith("1974-09")]
    rest = [float(r["curve_pct"]) for r in records if not r["utc"].startswith("1974-09")]
    points = sorted(rest + [incident])
    start = int(min(points)) - 1
    end = int(max(points)) + 1

    def pos(t):
        return 102 + 1155 * (t - start) / (end - start)

    rule(102, 861, 1257, 861)
    for j in range(start, end + 1):
        rule(pos(j), 861, pos(j), 867, FAINT)
        label(pos(j), 888, f"{j}%", 17, FAINT, align="middle")
    levels = []
    for t in points:
        j = next((k for k, endx in enumerate(levels) if pos(t) - endx >= 14), len(levels))
        if j == len(levels):
            levels.append(pos(t))
        levels[j] = pos(t)
        dot(pos(t), 848 - j * 14, 7 if t == incident else 5.5, GOLD if t == incident else CYAN)
    label(68, 940, f"September 1974    {incident:+.1f}%", 22, GOLD, True)
    label(450, 940, f"Median of 55 other nights    {median(rest):+.1f}%", 22, CYAN, True)
    label(1295, 940, "Five nights fell lower", 21, FAINT, align="end")
    OUT.append("</svg>")
    (HERE / "shutdown.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
