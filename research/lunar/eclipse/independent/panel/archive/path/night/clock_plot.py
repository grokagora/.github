"""Show the shared clock residual against thermal and seismic readings."""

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
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="795" viewBox="0 0 1360 795" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Apollo 15’s clock tracked a thermometer</title>',
            '<desc id="description">After allowing for the processor, annual cycle and linear drift, timing varies closely with the processor temperature reading. There is little overall association with short-period seismometer readings.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(51, 48, "APOLLO 15     /     HADLEY     /     1971–1977", 20, CYAN, True)
    label(1309, 48, "GROKAGORA     /     LUNAR ARCHIVE", 18, FAINT, True, "end")
    label(49, 109, "Apollo 15’s clock tracked a thermometer", 48, INK, True)
    label(
        51,
        151,
        "Each dot is one of 76 lunar midnights. Both plots use the same timing measurements.",
        24,
        FAINT,
    )
    rule(51, 179, 1309, 179)
    panels = [
        (118, "at30", "Processor thermometer  /  counts", "−0.970", -8, 8, 4),
        (790, "log_clean", "Seismometer  /  log fluctuation", "+0.028", -0.24, 0.12, 0.06),
    ]
    for left, key, title, corr, low, high, tick in panels:

        def x(v, left=left):
            return left + 16 * (v + 13)

        def y(v, low=low, high=high):
            return 596 - 313 * (v - low) / (high - low)

        label(left, 222, title, 23, INK, True)
        label(left, 258, "Correlation  " + corr, 21, FAINT)
        for i in range(round((high - low) / tick) + 1):
            v = round(low + tick * i, 2)
            rule(left, y(v), left + 512, y(v))
            label(left - 18, y(v) + 6, f"{v:g}", 17, FAINT, False, "end")
        for v in [-10, 0, 10]:
            rule(x(v), 283, x(v), 596)
            label(x(v), 625, v, 18, FAINT, False, "middle")
        for r in rows:
            OUT.append(f"<g><title>{r['utc'][:10]} UTC, processor {r['processor']}</title>")
            dot(x(float(r["ppm"])), y(float(r[key])), 4.8, CYAN if r["processor"] == "X" else GOLD)
            OUT.append("</g>")
        label(left + 256, 666, "Frame interval  /  parts per million", 20, INK, True, "middle")
    rule(51, 696, 1309, 696)
    for i, c in enumerate([CYAN, GOLD]):
        dot(63 + 192 * i, 737, 6, c)
        label(80 + 192 * i, 744, "Processor " + ("X" if i == 0 else "Y"), 20, FAINT)
    label(
        472,
        744,
        "Both axes remove processor offsets, the annual cycle and linear drift.",
        21,
        FAINT,
    )
    OUT.append("</svg>")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    with (HERE / "clock_points.csv").open() as fp:
        draw(list(csv.DictReader(fp)))
    output = "\n".join(OUT) + "\n"
    path = HERE / "clock.svg"
    if parser.parse_args().check:
        if path.read_text() != output:
            raise ValueError("clock.svg differs")
    else:
        path.write_text(output)
