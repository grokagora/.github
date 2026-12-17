"""Show the individual nights contributing to the simultaneous station comparison."""

import csv
import sys
from collections import defaultdict
from datetime import datetime
from math import cos, exp, log, tau
from pathlib import Path
from statistics import correlation, linear_regression

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, GRID, INK, OUT, RED, dot, label, rule

YEAR = 365.2422


def panel(x, name, color, times, values, limits):
    low, high = limits
    positions = [((t - datetime(1972, 1, 1)).total_seconds() / 86400) % YEAR for t in times]
    wave = [cos(tau * (d - 31) / YEAR) for d in positions]
    signal = [log(v) for v in values]
    slope, intercept = linear_regression(wave, signal)
    r = correlation(wave, signal)

    def xy(day, value):
        return x + day * 350 / YEAR, 588 - 312 * (value - low) / (high - low)

    label(x - 48, 233, name, 29, color, True)
    label(x + 350, 233, f"r = {r:+.3f}", 25, INK, True, "end")
    for value in (low, (low + high) / 2, high):
        left, y = xy(0, value)
        label(left - 11, y + 6, f"{value:.2f}", 18, FAINT, False, "end")
        rule(left, y, left + 350, y)
    for day, month in [(0, "Jan"), (91, "Apr"), (182, "Jul"), (274, "Oct")]:
        xx, y = xy(day, low)
        rule(xx, y, xx, y - 312, GRID)
        label(xx, y + 32, month, 20, FAINT, False, "middle")
    for day, v in zip(positions, values):
        dot(*xy(day, v), 4.4, color)
    fit = [xy(d, exp(intercept + slope * cos(tau * (d - 31) / YEAR))) for d in range(366)]
    points = " ".join(f"{a:.2f},{b:.2f}" for a, b in fit)
    OUT.append(f'<polyline points="{points}" stroke="{INK}" stroke-width="3" fill="none"/>')
    label(
        x + 175,
        686,
        f"{100 * (exp(2 * slope) - 1):+.1f}%   /   February vs August",
        21,
        color,
        True,
        "middle",
    )


def main():
    data = defaultdict(dict)
    with (HERE / "simultaneous.csv").open() as fp:
        for r in csv.DictReader(fp):
            if int(r["blocks"]) >= 1080:
                data[datetime.fromisoformat(r["utc"])][r["station"]] = float(r["rms"])
    times = sorted(t for t, sites in data.items() if len(sites) == 3)
    if len(times) != 62:
        raise ValueError("Check common coverage")
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="850" viewBox="0 0 1400 850" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Three Apollo stations in the same 62 windows</title>',
            '<desc id="description">Calendar variation in raw digital fluctuations. The February correlation was 0.095 at Apollo 14, 0.615 at Apollo 15 and minus 0.256 at Apollo 16.</desc>',
            f'<rect width="1400" height="850" fill="{BG}"/>',
        ]
    )
    label(51, 49, "LUNAR SEISMOLOGY     /     1972–1977", 20, CYAN, True)
    label(1349, 49, "GROKAGORA     /     LUNAR ARCHIVE", 18, FAINT, False, "end")
    label(49, 108, "Three stations listening at the same time", 49, INK, True)
    label(
        51,
        151,
        "Each panel shows the same 62 six-hour windows, centered on lunar midnight at Apollo 15.",
        25,
        FAINT,
    )
    rule(51, 176, 1349, 176)
    for i, (color, limits) in enumerate(
        [(GOLD, (0.15, 0.75)), (CYAN, (0.45, 0.75)), (RED, (0.45, 1.05))]
    ):
        panel(
            100 + 448 * i,
            f"Apollo {14 + i}",
            color,
            times,
            [data[t][f"S{14 + i}"] for t in times],
            limits,
        )
    rule(51, 736, 1349, 736)
    label(
        51,
        777,
        "Dots show typical fluctuations in digital counts. Each vertical scale covers a different range.",
        22,
        FAINT,
    )
    label(
        51,
        815,
        "White curves fit a fixed February cosine to log counts. Percentages compare the fitted values six months apart.",
        22,
        INK,
    )
    OUT.append("</svg>")
    (HERE / "sites.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
