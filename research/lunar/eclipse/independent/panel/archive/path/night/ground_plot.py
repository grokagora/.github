"""Plot the geophone delay and the two nightly series on the matched dates."""

import csv
import sys
from datetime import datetime
from math import expm1
from pathlib import Path

HERE = Path(__file__).parent
GREEN = "#103f3d"
AMBER = "#ac5724"


def table(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


def line(points, color, width=3, dash="none"):
    path = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    return f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}" stroke-linejoin="round"/>'


def text(x, y, label, size=22, anchor="start", color=GREEN, font="Arial,sans-serif"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" fill="{color}">{label}</text>'


def chart():
    lag = table("ground_lags.csv")
    nights = table("ground_nights.csv")
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="1010" viewBox="0 0 1320 1010" role="img" aria-labelledby="title desc">'
    yield '<title id="title">The Apollo 17 delay and the Apollo 15 seasonal signal</title>'
    yield '<desc id="desc">The geophone records align near 1.39 seconds. The match strength shows little association with the Hadley power ratio on eight sampled nights, with correlation 0.08.</desc>'
    yield '<rect width="100%" height="100%" fill="#fff8eb"/>'
    yield text(
        58, 54, "G R O K A G O R A     /     A P O L L O   1 5   +   1 7      ·      1 9 7 6 – 7 7", 18
    )
    yield text(55, 120, "A repeatable delay at Apollo 17", 55, font="Georgia,serif")
    yield text(
        58,
        166,
        "The 3–8 Hz recordings from geophones 3 and 4 line up again about 1.39 seconds apart.",
        25,
    )
    yield text(120, 226, "Average correlation", 21)
    yield line([(784, 218), (824, 218)], GREEN, 4)
    yield text(836, 225, "Recorded", 21)
    yield line([(1013, 218), (1053, 218)], AMBER, 3)
    yield text(1066, 225, "Time-shifted", 21, color=AMBER)

    def x(s):
        return 120 + 280 * s

    def y(v):
        return 383 - 4590 * v

    yield f'<rect x="{x(1.15)}" y="249" width="140" height="230" fill="#dbe5d2"/>'
    for v in [-0.02, -0.01, 0, 0.01, 0.02]:
        yield line([(120, y(v)), (1240, y(v))], "#889f8c" if not v else "#d2d7c6", 1.3)
        yield text(101, y(v) + 7, f"{v:.2f}", 19, "end")
    for key, color, width in (("all_shift", AMBER, 2.4), ("all", GREEN, 3.8)):
        yield line(
            [(x(float(r["seconds"])), y(float(r[key]))) for r in lag if 0 <= float(r["seconds"]) <= 4],
            color,
            width,
        )
    for i in range(9):
        yield text(x(i / 2), 508, f"{i / 2:g} s", 20, "middle")
    yield text(x(1.4), 272, "1.39 s", 21, "middle")
    yield text(58, 589, "Did the two records rise together?", 43, font="Georgia,serif")
    yield text(
        58,
        635,
        "Across eight shared lunar nights the correlation was +0.08. Each point combines three to six hours.",
        23,
    )
    yield line([(124, 685), (161, 685)], GREEN, 4)
    yield text(174, 692, "Apollo 17  ·  strength of the delayed match", 22)
    yield line([(715, 685), (752, 685)], AMBER, 4)
    yield text(765, 692, "Apollo 15  ·  3–8 to 10–26.5 Hz power ratio", 22, color=AMBER)

    def pct(p):
        return 824 - 3.52 * p

    for p in [-20, -10, 0, 10, 20, 30]:
        yield line([(120, pct(p)), (1240, pct(p))], "#889f8c" if not p else "#d2d7c6", 1.3)
        yield text(102, pct(p) + 7, f"{p}%", 19, "end")
    dates = [datetime.fromisoformat(r["midnight"]) for r in nights]
    xs = [147 + 1060 * (d - dates[0]) / (dates[-1] - dates[0]) for d in dates]
    for key, color in (("arrival", GREEN), ("hadley", AMBER)):
        coords = [(t, pct(100 * expm1(float(r[key])))) for t, r in zip(xs, nights)]
        yield line(coords, color, 3.2)
        for t, h in coords:
            if key == "arrival":
                yield f'<circle cx="{t}" cy="{h}" r="7" fill="{color}"/>'
            else:
                yield f'<rect x="{t - 6}" y="{h - 6}" width="12" height="12" fill="{color}"/>'
    for t, d in zip(xs, dates):
        yield text(t, 938, d.strftime("%b %y"), 19, "middle")
    yield text(
        58,
        987,
        "Changes from each measure’s time-of-night baseline. The connecting lines span gaps in coverage.",
        20,
    )
    yield "</svg>"


if __name__ == "__main__":
    path = HERE / "ground.svg"
    svg = "\n".join(chart()) + "\n"
    if "--check" in sys.argv:
        if path.read_text() != svg:
            raise ValueError(f"{path.name} changed")
    else:
        path.write_text(svg)
