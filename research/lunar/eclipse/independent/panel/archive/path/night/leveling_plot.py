"""Draw the per-frame range of the five-minute recording around the Z power commands."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).parent


def draw():
    with (HERE / "leveling_trace.csv").open() as fp:
        data = [r for r in csv.DictReader(fp) if -60 <= float(r["seconds"]) < 240]
    a, b = [float(r["seconds"]) for r in data if r["octal"] == "072"]
    left, right = 60 + (a + 60) * 4, 60 + (b + 60) * 4
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="630" viewBox="0 0 1320 630" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Three minutes of quiet at Apollo 15</title>'
    yield '<desc id="desc">The repeating signal disappears between two Z motor power commands. Each vertical stroke spans the recorded minimum and maximum of one telemetry frame.</desc>'
    yield '<rect width="100%" height="100%" fill="#fff8eb"/>'
    yield f'<rect x="{left}" y="161" width="{right - left:.2f}" height="363" fill="#e1e9da"/>'
    yield '<g text-anchor="middle" fill="#103f3d">'
    yield '<text x="660" y="71" font-family="Georgia,serif" font-size="52">Three minutes of quiet at Apollo 15</text>'
    yield '<g stroke="#103f3d" stroke-width="2.5" stroke-linecap="round">'
    for row in data:
        x = 60 + (float(row["seconds"]) + 60) * 4
        low, high = (423 - 0.74 * (int(row[k]) - 500) for k in ("minimum", "maximum"))
        yield f'<path d="M{x:.2f} {low:.2f}V{high:.2f}"/>'
    yield "</g>"
    for x, stamp in zip(
        (left, right), [r["frame_utc"][11:19] for r in data if r["octal"] == "072"], strict=True
    ):
        yield f'<path d="M{x:.2f} 151V530" stroke="#a25e21" stroke-width="2" stroke-dasharray="7 6"/>'
        yield f'<text x="{x:.2f}" y="133" font-size="24" fill="#955524" font-family="monospace">{stamp} UTC</text>'
    yield '<text x="660" y="282" font-family="Georgia,serif" font-size="40">Two Z motor power commands</text>'
    yield '<text x="660" y="326" font-family="sans-serif" font-size="26">179.924 seconds apart</text>'
    yield '<text x="660" y="584" font-family="sans-serif" font-size="24">22 September 1971  ·  Five minutes of short-period counts  ·  Range per telemetry frame</text>'
    yield "</g></svg>"


if __name__ == "__main__":
    path = HERE / "leveling.svg"
    svg = "\n".join(draw()) + "\n"
    if "--check" in sys.argv:
        if path.read_text() != svg:
            raise ValueError("leveling.svg changed")
    else:
        path.write_text(svg)
