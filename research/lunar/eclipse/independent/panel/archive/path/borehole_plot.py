"""Draw the mapped Apollo 15 heat-flow drill and the detector's line toward the Sun."""

import csv
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = "#fcf7e9"
GRAY = "#b9cad7"
SUN = "#ffb56a"
MINT = "#68e6d3"


def label(x, y, text, size, color=TEXT, weight=400, align="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-weight="{weight}">{text}</text>'


def plot(rows):
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="680" viewBox="0 0 1160 680" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">'
    yield '<title id="title">The commander was north of the sunlight path</title>'
    yield '<desc id="description">Plan view. The Sun was east-southeast of the solar cells. The drill site was north of them in both NASA layouts.</desc>'
    yield '<rect width="1160" height="680" fill="#101d29"/>'
    yield label(45, 42, "APOLLO 15    /    1 AUGUST 1971    /    17:10 UTC", 20, MINT, 700)
    yield label(45, 101, "Could the commander cast the shadow?", 48, TEXT, 700)
    yield '<path d="M45 134H1115 M673 163V622" stroke="#394e5e" stroke-width="2"/>'
    scale = 40
    x0, y0 = 286, 535
    for north in (0, 2, 4, 6, 8):
        y = y0 - scale * north
        yield f'<path d="M105 {y}h538" stroke="#2f414f" stroke-width="1"/>'
        yield label(92, y + 6, f"{north} m", 17, GRAY, 400, "end")
    yield label(48, 170, "NORTH  ↑", 17, GRAY, 700)
    for r, name, color in zip(
        rows[:2], ["Second borehole", "Alternate location"], [MINT, GRAY], strict=True
    ):
        x, y = x0 + scale * float(r["east_m"]), y0 - scale * float(r["north_m"])
        yield f'<circle cx="{x}" cy="{y}" r="8" fill="{color}"/>'
        yield label(x + 17, y + 7, name, 23, color, 700)
    detector_x, detector_y = x0 - scale * 0.34, y0 - scale * 0.34
    theta = radians(float(rows[0]["az_deg"]))
    end_x, end_y = detector_x + scale * 8 * sin(theta), detector_y - scale * 8 * cos(theta)
    yield f'<rect x="{x0 - 14}" y="{y0 - 14}" width="28" height="28" fill="#233849" stroke="{TEXT}" stroke-width="2"/>'
    yield f'<path d="M{detector_x} {detector_y}L{end_x} {end_y}l-20 2m20 -2l-15 -13" stroke="{SUN}" stroke-width="4" fill="none"/>'
    yield f'<circle cx="{detector_x}" cy="{detector_y}" r="7" fill="{SUN}"/>'
    yield label(detector_x - 15, detector_y - 10, "Solar cells", 22, SUN, 700, "end")
    yield label(x0, y0 + 56, "Central station", 21, TEXT, 400, "middle")
    yield label(459, 575, "Toward Sun", 22, SUN, 700)
    yield label(716, 205, "At the drill", 30, MINT, 700)
    yield label(716, 249, "TV shows the commander", 25)
    yield label(716, 283, "working at the borehole.", 25)
    yield label(716, 317, "Both estimates place it", 25)
    yield label(716, 351, "over 6 m north of the station.", 25)
    yield label(716, 424, "At the solar cells", 30, SUN, 700)
    yield label(716, 468, "Only an object east and", 25)
    yield label(716, 502, "slightly south of the cells", 25)
    yield label(716, 536, "could block the direct Sun.", 25)
    yield label(716, 587, "Solar azimuth 107°", 22, GRAY, 700)
    yield label(
        45,
        660,
        "Approximate plan view from the mission report and preliminary site map. The two dots represent one drill site.",
        19,
        GRAY,
    )
    yield "</svg>"


if __name__ == "__main__":
    with (HERE / "borehole.csv").open() as fp:
        svg = "\n".join(plot(list(csv.DictReader(fp))))
    (HERE / "borehole.svg").write_text(svg + "\n")
