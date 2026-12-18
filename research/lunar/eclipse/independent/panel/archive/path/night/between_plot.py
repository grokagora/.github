"""Plot the measured relative power of each lunar night against the fixed February curve."""

import csv
import sys
from datetime import datetime
from math import cos, expm1, log1p, pi
from pathlib import Path

HERE = Path(__file__).parent
ORIGIN = datetime(1975, 1, 1)
END = datetime(1977, 10, 1)
EPOCH = datetime(1972, 2, 1)


def x(t):
    return 125 + 1110 * (t - ORIGIN).total_seconds() / (END - ORIGIN).total_seconds()


def y(pct):
    return 445 - 4.85 * pct


def chart():
    with (HERE / "between_ratio.csv").open() as fp:
        records = list(csv.DictReader(fp))
    with (HERE / "between_range.csv").open() as fp:
        (r,) = [v for v in csv.DictReader(fp) if v["screen"] == "all" and v["metric"] == "ratio"]
    amplitude = log1p(float(r["feb_pct"]) / 100) / 2
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="760" viewBox="0 0 1320 760" role="img" aria-labelledby="title desc">'
    yield '<title id="title">A seasonal pattern in Apollo 15’s quiet hours</title>'
    yield '<desc id="desc">The ratio of 3–8 to 10–26.5 Hz power is higher toward February in the fit. There is substantial scatter, especially in 1977.</desc>'
    yield '<rect width="100%" height="100%" fill="#fff8eb"/>'
    yield '<g font-family="Arial,sans-serif" fill="#103f3d" font-size="21">'
    yield '<text x="66" y="52" font-size="19" letter-spacing="2">GROKAGORA    /    APOLLO 15    /    HADLEY    ·    1975–77</text>'
    yield '<text x="63" y="113" font-family="Georgia,serif" font-size="49">The balance of frequencies changed with the season</text>'
    yield '<text x="66" y="158" font-size="23">Change in the 3–8 Hz to 10–26.5 Hz power ratio, adjusted for time of night</text>'
    for pct in range(-20, 51, 10):
        opacity = 0.35 if pct == 0 else 0.13
        yield f'<path d="M125 {y(pct)}H1235" stroke="#103f3d" stroke-opacity="{opacity}"/>'
        yield f'<text x="108" y="{y(pct) + 7}" text-anchor="end">{pct}%</text>'
    for yr in (1975, 1976, 1977):
        for month in (1, 7):
            t = datetime(yr, month, 1)
            yield f'<path d="M{x(t):.2f} 202V570" stroke="#103f3d" stroke-opacity=".13"/>'
            yield f'<text x="{x(t):.2f}" y="596" text-anchor="middle">{t:%b %Y}</text>'
    curve = []
    for i in range(501):
        t = ORIGIN + (END - ORIGIN) * (i / 500)
        phase = 2 * pi * (t - EPOCH).total_seconds() / (365.2422 * 86400)
        curve.append(f"{x(t):.2f},{y(100 * expm1(amplitude * cos(phase))):.2f}")
    yield f'<polyline points="{" ".join(curve)}" stroke="#ac6129" stroke-width="4" fill="none"/>'
    for row in records:
        t = datetime.fromisoformat(row["midnight"])
        yield f'<circle cx="{x(t):.2f}" cy="{y(float(row["ratio_percent"])):.2f}" r="7.5" stroke="#fff8eb" stroke-width="2" fill="#103f3d"/>'
    yield '<circle cx="77" cy="650" r="7.5" fill="#103f3d"/><text x="99" y="658">31 lunar nights · 175 hours</text>'
    yield '<path d="M455 650h48" stroke="#ac6129" stroke-width="4"/>'
    yield '<text x="522" y="658">The fitted ratio was 24% higher in February than in August.</text>'
    yield '<text x="66" y="714" font-size="21">The curve assumes a February peak. The readings alone cannot identify what caused the change.</text>'
    yield "</g></svg>"


if __name__ == "__main__":
    path = HERE / "between.svg"
    svg = "\n".join(chart()) + "\n"
    if "--check" in sys.argv:
        if path.read_text() != svg:
            raise ValueError(f"{path.name} changed")
    else:
        path.write_text(svg)
