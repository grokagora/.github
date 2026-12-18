"""Show the three overlapping solar observations and the eclipse on the same channels."""

import csv
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PAPER = "#fcf7e9"
GRAY = "#b9cad7"
SUN = "#68e6d3"
SHADE = "#ffb56a"


def label(x, y, value, size=25, color=PAPER, weight=400, anchor="middle"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
        f'font-size="{size}" font-weight="{weight}">{value}</text>'
    )


def draw(rows):
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="670" viewBox="0 0 1320 670" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">'
    yield '<title id="title">Daylight between two low readings</title>'
    yield '<desc id="description">A normal Apollo 14 reading between two near-dark Apollo 15 readings. During an eclipse all three channels went nearly dark.</desc>'
    yield '<rect width="1320" height="670" fill="#101d29"/>'
    yield label(
        48,
        47,
        "LUNAR ARCHIVE    /    1 AUGUST 1971    /    RECEIVED AT CARNARVON",
        20,
        SUN,
        700,
        "start",
    )
    yield label(48, 110, "Daylight between two low readings", 51, PAPER, 700, "start")
    yield label(
        48,
        155,
        "Two Apollo stations sent these solar readings to Earth in just over nine seconds.",
        26,
        GRAY,
        400,
        "start",
    )
    for y in (190, 369, 439, 506, 573):
        yield f'<path d="M48 {y}H1272" stroke="#394e5e" stroke-width="1.5"/>'
    for y, title in (
        (236, "1 AUG  /  UTC"),
        (280, "Station and cell"),
        (339, "Recorded count"),
        (414, "Ten-minute median"),
        (481, "6 Aug  /  Eclipse"),
        (548, "6 Aug  /  Sunlight"),
    ):
        yield label(48, y, title, 24, GRAY, 700 if y == 236 else 400, "start")
    sample = [r for r in rows if r["event"] == "level" and "17:10:40" < r["utc"][11:] < "17:10:50"]
    for x, row in zip((442, 775, 1104), sample, strict=True):
        site, ch = row["site"], row["channel"]
        color = SUN if site == "14" else SHADE
        yield label(x, 236, row["utc"][11:], 27, color, 700)
        yield label(x, 280, f"Apollo {site}   /   {ch}", 25)
        yield label(x, 343, row["count"], 54, color, 700)
        for event, y in (("level", 414), ("totality", 481), ("sunlight", 548)):
            values = [
                int(r["count"])
                for r in rows
                if r["site"] == site and r["channel"] == ch and r["event"] == event
            ]
            text = (
                f"{median(values):g}"
                if event == "level"
                else str(min(values))
                if min(values) == max(values)
                else f"{min(values)}–{max(values)}"
            )
            yield label(x, y, text, 30, SHADE if event == "totality" else PAPER, 700)
    yield label(
        48,
        614,
        "Five days later all three channels went nearly dark as Earth blocked the Sun.",
        24,
        PAPER,
        700,
        "start",
    )
    yield label(
        48,
        648,
        "The last two rows show ranges over 11 readings per cell, from 19:40 and 22:15 UTC. Counts are specific to each cell.",
        21,
        GRAY,
        400,
        "start",
    )
    yield "</svg>"


if __name__ == "__main__":
    with (HERE / "simultaneous.csv").open() as fp:
        svg = "\n".join(draw(list(csv.DictReader(fp))))
    (HERE / "simultaneous.svg").write_text(svg + "\n")
