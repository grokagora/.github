"""Draw the unconnected cell samples relative to the two transcript entries."""

import csv
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
INK = "#f6f1de"
SECONDARY = "#b1c2cf"
GOLD = "#ffca62"
CYAN = "#66e0d5"
BG = "#101d29"
GRID = "#30404e"
OUT = []


def label(x, y, msg, size, color=INK, bold=False, align="start"):
    weight = 700 if bold else 400
    OUT.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
               f'font-weight="{weight}" text-anchor="{align}">{escape(str(msg))}</text>')


def rule(x, y, x2, y2, color, width=1):
    OUT.append(f'<path d="M{x:.2f} {y:.2f} L{x2:.2f} {y2:.2f}" stroke="{color}" stroke-width="{width}"/>')


def position(seconds):
    return 650 + 2.8 * seconds


def panel(site, filename, call, title, top):
    with (HERE / filename).open() as fp:
        rows = [r for r in csv.DictReader(fp) if r["cell"]]
    label(64, top, f"APOLLO {site}", 24, GOLD, True)
    label(237, top, title, 24, INK, True)
    label(1330, top, call.strftime("%d %b %Y   /   %H:%M:%S UTC"), 22, SECONDARY, align="end")
    for sec in range(-120, 241, 60):
        x = position(sec)
        rule(x, top+48, x, top+274, CYAN if sec == 0 else GRID, 2 if sec == 0 else 1)
        txt = "Radio call" if sec == 0 else f"{sec//60:+d} min".replace("-", "−")
        label(x, top+37, txt, 19, CYAN if sec == 0 else SECONDARY, align="middle")
    for i, ch in enumerate(["AX4", "AX5", "AX6"]):
        y = top + 113 + 76*i
        rule(221, y, 1330, y, GRID)
        label(64, y-14, f"Cell {i+1}", 21, INK, True)
        label(150, y-14, ch, 17, SECONDARY)
        for row in rows:
            delta = (datetime.fromisoformat(row["utc"])-call).total_seconds()
            if row["cell"] != ch or not -146 <= delta <= 239:
                continue
            n = int(row["count"])
            x = position(delta)
            h = y - .78*n
            OUT.append(f'<g><title>{ch} at {row["utc"][11:]} UTC, {n} counts</title>')
            if n <= 1:
                OUT.append(f'<circle cx="{x:.2f}" cy="{h:.2f}" r="16" fill="{CYAN}"/>')
                label(x, h+7, n, 21, BG, True, "middle")
            else:
                rule(x, h, x, y, "#967c48", 2)
                OUT.append(f'<circle cx="{x:.2f}" cy="{h:.2f}" r="6.5" fill="{GOLD}"/>')
                label(x, h-12, n, 18, INK, False, "middle")
            OUT.append('</g>')


def draw():
    OUT.extend([('<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="940" viewBox="0 0 1400 940" '
                'font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">'),
                '<title id="title">Two moonwalks, two possible shadows</title>',
                ('<desc id="description">Solar cell counts fell to zero or one in all three Apollo 14 channels and '
                'two Apollo 15 channels near radio calls about the station level. Each mark is one sample.</desc>'),
                f'<rect width="1400" height="940" fill="{BG}"/>'])
    label(64, 51, "GROKAGORA     /     APOLLO TELEMETRY", 19, CYAN, True)
    label(64, 114, "Two moonwalks, two possible shadows", 52, INK, True)
    label(64, 156, "Each dot is a solar-cell reading. The station sampled each cell once every 54 seconds.", 25, SECONDARY)
    rule(64, 187, 1330, 187, GRID, 2)
    panel(14, "station.csv", datetime(1971, 2, 6, 12, 0, 22), "Commander reports the station alignment", 228)
    rule(64, 531, 1330, 531, GRID, 2)
    panel(15, "hadley.csv", datetime(1971, 8, 1, 17, 10, 43), "Pilot asks about the bubble level", 574)
    rule(64, 878, 1330, 878, GRID, 2)
    label(64, 916, "Raw counts   /   Zero or one highlighted in teal", 20, SECONDARY)
    label(1330, 916, "JAXA DARTS   +   Apollo Lunar Surface Journal", 20, SECONDARY, align="end")
    OUT.append('</svg>')
    (HERE / "visits.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
