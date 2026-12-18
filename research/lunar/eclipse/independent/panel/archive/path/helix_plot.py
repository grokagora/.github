"""Plot the measured antenna edges and two independent brightness samples."""

import csv
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
TEXT = "#fcf7e9"
GRAY = "#b9cad7"
MINT = "#68e6d3"
GOLD = "#ffb56a"
GRID = "#324452"


def text(x, y, label, size, color=TEXT, weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" fill="{color}" font-weight="{weight}">{label}</text>'


def xpos(t):
    return 222 + (t - 91.5) * 35


def path(rows, key, base, scale, offset, color):
    points = " ".join(f"{xpos(r['clip_s']):.1f},{base - (r[key] - offset) * scale:.1f}" for r in rows)
    return f'<polyline points="{points}" stroke="{color}" stroke-width="2.4" fill="none" stroke-linejoin="round"/>'


def draw(rows):
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="780" viewBox="0 0 1240 780" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">'
    yield '<title id="title">The upper antenna shifts and returns</title>'
    yield '<desc id="description">Rightward movement near 99 seconds is largest on the upper shaft, smaller at its collar and absent at the lower mast. Two fixed pixels near the tip reverse brightness.</desc>'
    yield '<rect width="1240" height="780" fill="#101d29"/>'
    yield text(44, 45, "APOLLO 15   /   ROVER TV   /   1 AUGUST 1971", 20, MINT, 700)
    yield text(44, 103, "The antenna shifts in the TV picture", 49, TEXT, 700)
    yield text(
        44,
        149,
        "Its upper edge moves five pixels to the right as the backpack comes alongside.",
        26,
        GRAY,
    )
    for start, label in [(98.8, "Shift"), (108.8, "Later overlap")]:
        x = xpos(start)
        yield f'<rect x="{x}" y="226" width="42" height="452" fill="#213947"/>'
        yield text(x + 21, 207, label, 20, MINT, 700, "middle")
    for t in (92, 96, 100, 104, 108, 112, 116):
        x = xpos(t)
        yield f'<path d="M{x} 226V678" stroke="{GRID}"/>'
        yield text(x, 707, t, 19, GRAY, 400, "middle")
    yield text(700, 749, "Seconds into the rover TV clip", 22, GRAY, 400, "middle")
    for y, key, name in [
        (300, "upper", "Upper edge"),
        (395, "collar", "Collar"),
        (490, "mast", "Lower mast"),
    ]:
        baseline = median(r[key] for r in rows if 96.8 <= r["clip_s"] < 98)
        yield text(44, y - 23, name, 22, TEXT, 700)
        yield text(44, y + 4, "pixels", 18, GRAY)
        for v in (0, 5):
            y1 = y - 11 * v
            yield f'<path d="M222 {y1}H1185" stroke="{GRID}"/>'
            yield text(210, y1 + 6, str(v), 17, GRAY, 400, "end")
        yield path(rows, key, y, 11, baseline, MINT)
    yield text(44, 575, "Brightness", 22, TEXT, 700)
    yield text(44, 609, "Column 198", 19, MINT, 700)
    yield text(44, 640, "Column 203", 19, GOLD, 700)
    for v in (0, 255):
        y = 676 - v * 0.5
        yield f'<path d="M222 {y}H1185" stroke="{GRID}"/>'
        yield text(210, y + 6, v, 17, GRAY, 400, "end")
    yield path(rows, "gray_198_17", 676, 0.5, 0, MINT)
    yield path(rows, "gray_203_17", 676, 0.5, 0, GOLD)
    yield "</svg>"


if __name__ == "__main__":
    with (HERE / "helix.csv").open() as fp:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(fp)]
    (HERE / "helix.svg").write_text("\n".join(draw(rows)) + "\n")
