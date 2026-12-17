"""Locate the station thermometers and show the successive housekeeping scans."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, GRID, INK, OUT, dot, label, rule


def station():
    label(51, 218, "Sunshield viewed from above", 25, INK, True)
    label(51, 253, "Layout from Apollo 15 drawing 3.1", 19, FAINT)
    OUT.append(
        f'<path d="M56 374L139 291H457V648H56Z" fill="#192d3c" stroke="{FAINT}" stroke-width="2"/>'
    )
    for x, y, color, name, tx, ty in (
        (259, 433, FAINT, "AT2", 150, 415),
        (255, 469, CYAN, "AT1", 146, 476),
        (284, 522, INK, "Bubble level", 208, 550),
        (434, 644, GOLD, "Cells and AX2", 335, 619),
    ):
        rule(x, y, tx + 6, ty - 7, color, 1.6)
        dot(x, y, 11, BG)
        dot(x, y, 7, color)
        label(tx, ty, name, 21, color, True, "end")
    label(256, 705, "SCHEMATIC   /   POSITIONS APPROXIMATE", 16, FAINT, True, "middle")


def table(records, left, minute, title, caption):
    label(left, 218, title, 26, INK, True)
    label(left, 253, caption, 19, FAINT)
    first = next(i for i, r in enumerate(records) if r["utc"][11:16] == minute and r["slot"] == "27")
    for j in range(4):
        x = left + 39 + 85 * j
        center = first + (j - 1) * 5
        scan = records[center - 1 : center + 4]
        if [r["slot"] for r in scan] != ["26", "27", "30", "41", "42"]:
            raise ValueError(f"Unexpected scan around {minute}")
        label(x, 316, scan[1]["utc"][14:19], 19, INK if j == 1 else FAINT, False, "middle")
        for i, (k, color) in enumerate([(0, GOLD), (3, GOLD), (1, CYAN), (4, FAINT), (2, CYAN)]):
            value = int(scan[k]["count"])
            highlight = (i < 2 and value < 2) or (i == 2 and value == 169) or (i == 4 and value > 244)
            label(x, 376 + i * 60, value, 30, color if highlight else FAINT, highlight, "middle")
    label(
        left,
        675,
        "Two low cell readings" if minute == "17:10" else "All sampled cells bright",
        23,
        GOLD if minute == "17:10" else INK,
        True,
    )


def draw():
    with (HERE / "readings.csv").open() as fp:
        records = [
            r
            for r in csv.DictReader(fp)
            if r["utc"].startswith("1971-08")
            and r["slot"] in ("26", "27", "30", "41", "42")
            and not r["rejection"]
        ]
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="850" viewBox="0 0 1400 850" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Two visits to the Apollo 15 station</title>',
            '<desc id="description">AT1 is near the level. It fell to 169 during both visits. Solar cells 2 and 3 returned 1 and 0 during the first visit only.</desc>',
            f'<rect width="1400" height="850" fill="{BG}"/>',
        ]
    )
    label(51, 49, "APOLLO 15     /     HADLEY     /     1 AUGUST 1971", 20, CYAN, True)
    label(1349, 49, "GROKAGORA     /     LUNAR ARCHIVE", 18, FAINT, False, "end")
    label(49, 108, "The thermometer beside the bubble level", 49, INK, True)
    label(
        51,
        151,
        "Its reading fell at both visits. The cause of the rapid change is still open.",
        25,
        FAINT,
    )
    rule(51, 176, 1349, 176)
    station()
    rule(499, 206, 499, 710)
    for i, name in enumerate(["AT1 time", "Cell 2", "Cell 3", "AT1", "AT2", "Plate AX2"]):
        label(532, 315 + i * 60, name, 20, [FAINT, GOLD, GOLD, CYAN, FAINT, CYAN][i], True)
        rule(532, 336 + i * 60, 1349, 336 + i * 60, GRID)
    table(records, 650, "17:10", "First visit", "The pilot asks about the level")
    table(records, 1018, "17:28", "Return visit", "Two suspect frames just before AT1")
    rule(51, 742, 1349, 742)
    label(
        51,
        779,
        "Times are minutes and seconds after 17:00 UTC, truncated to the second. Values are digital counts.",
        21,
        FAINT,
    )
    label(
        51,
        815,
        "Each column spans 9.66 seconds. The cells report about once every 54 seconds. A brief shadow could go unseen.",
        21,
        INK,
    )
    OUT.append("</svg>")
    (HERE / "visits.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
