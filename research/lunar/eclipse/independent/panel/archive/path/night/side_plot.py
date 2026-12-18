"""Plot a common power cycle from the six additional Apollo 15 tapes."""

import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule


def draw(rows):
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="850" viewBox="0 0 1360 850" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">An eight-minute cycle at Apollo 15</title>',
            '<desc id="description">A station power channel alternates between two levels. One of the ion detector thermometers follows the same rhythm on six lunar nights. Five other temperature channels show much smaller changes.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(51, 48, "APOLLO 15     /     HADLEY     /     1976–1977", 20, CYAN, True)
    label(1309, 48, "GROKAGORA     /     LUNAR ARCHIVE", 18, FAINT, True, "end")
    label(49, 109, "An eight-minute cycle at Apollo 15", 48, INK, True)
    label(
        51,
        150,
        "One thermometer inside the ion detector followed a rhythm in the station’s power supply.",
        24,
        FAINT,
    )
    rule(51, 176, 1309, 176)
    label(51, 216, "Station power monitor", 23, CYAN, True)
    label(1309, 216, "Mean deviation in digital counts", 19, FAINT, False, "end")
    label(51, 472, "Ion detector thermometer 4", 23, GOLD, True)
    label(1309, 472, "Other five thermometers in gray", 19, FAINT, False, "end")
    for center, scale in [(327, 8), (583, 0.7)]:
        for tick in [-1, 0, 1]:
            y = center - tick * 83
            label(96, y + 7, f"{scale * tick:g}", 18, FAINT, False, "end")
            rule(117, y, 1306, y)
        for k in range(5):
            x = 117 + 1189 * k / 4
            rule(x, center - 83, x, center + 83)
    for k in range(5):
        label(117 + 1189 * k / 4, 705, f"{k * 25}%", 18, FAINT, False, "middle")
    label(712, 743, "Position in one power cycle  /  465–470 seconds", 21, INK, True, "middle")
    rule(51, 772, 1309, 772)
    label(
        51,
        817,
        "Averages across six lunar nights, aligned using the power monitor alone. Each trace uses its own mean.",
        21,
        FAINT,
    )
    for key in ["ae5", "temp1", "temp2", "temp3", "temp5", "temp6", "temp4"]:
        color = CYAN if key == "ae5" else GOLD if key == "temp4" else FAINT
        center, scale = (327, 8) if key == "ae5" else (583, 0.7)
        points = [(117 + 1189 * float(r["phase"]), center - 83 * float(r[key]) / scale) for r in rows]
        line = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        width, opacity = (2, 0.55) if color == FAINT else (4, 1)
        OUT.append(
            f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="{width}" opacity="{opacity}"/>'
        )
        if color != FAINT:
            for x, y in points:
                dot(x, y, 5, color)
    OUT.append("</svg>")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    with (HERE / "side_cycle.csv").open() as fp:
        draw(list(csv.DictReader(fp)))
    output = "\n".join(OUT) + "\n"
    path = HERE / "side.svg"
    if parser.parse_args().check:
        if path.read_text() != output:
            raise ValueError("side.svg differs")
    else:
        path.write_text(output)
