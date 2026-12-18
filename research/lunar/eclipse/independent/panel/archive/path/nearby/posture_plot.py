"""Show two movements on TV and their corresponding seismic windows."""

import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule


def track(x, first, last, ticks, rows, series):
    def xpos(t):
        return x + (t - first) * 517 / (last - first)

    for value in (-15, -10, -5, 0, 5, 10, 15):
        y = 425 - value * 7
        label(x - 15, y + 6, value, 17, FAINT, align="end")
        rule(x, y, x + 517, y, width=2 if value == 0 else 1)
    for t in ticks:
        label(xpos(t), 567, f"{t:g} s", 18, FAINT, align="middle")
    for color, measure in series:
        points = []
        for t, r in rows.items():
            if first <= t <= last:
                y = 425 - 7 * (measure(r) - measure(rows[first]))
                points.append(f"{xpos(t):.2f},{y:.2f}")
        OUT.append(
            f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="4" stroke-linejoin="round"/>'
        )


def draw():
    with (HERE / "stem.csv").open() as fp:
        rows = {
            float(r["video_s"]): {
                k: int(v) for k, v in r.items() if v and (k.endswith(("_dy", "_dx")) or k == "x")
            }
            for r in csv.DictReader(fp)
        }
    with (HERE / "posture.csv").open() as fp:
        trials = [r for r in csv.DictReader(fp) if r["channel"] == "SP" and r["seconds"] == "5"]
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="955" viewBox="0 0 1360 955" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">Two movements, fifteen seconds apart</title>',
            '<desc id="description">First one astronaut leans back with the stem nearly still. After a joint lift the stem swings sideways. Seismic readings are higher during the second action across all seven clock offsets tested.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(57, 55, "APOLLO 15     /     2 AUGUST 1971     /     THIRD MOONWALK", 19, CYAN, True)
    label(54, 119, "Two movements, fifteen seconds apart", 50, INK, True)
    label(
        57,
        165,
        "The rover camera saw the difference. The seismometer recorded more motion the second time.",
        24,
        FAINT,
    )
    label(57, 229, "One astronaut leans back", 28, INK, True)
    label(717, 229, "The drill swings after both lift", 28, INK, True)
    label(57, 272, "Vertical shift in pixels", 20, FAINT)
    label(717, 272, "Sideways shift in pixels", 20, FAINT)
    for x, color, name in [
        (292, CYAN, "Backpack"),
        (465, GOLD, "Fitting"),
        (956, CYAN, "Fender"),
        (1099, GOLD, "Shaft"),
    ]:
        dot(x, 265, 6, color)
        label(x + 15, 272, name, 20, color, True)
    track(
        104,
        35,
        38,
        [35, 36, 37, 38],
        rows,
        [
            (CYAN, lambda r: r["land_dy"] - r["pack_dy"]),
            (GOLD, lambda r: r["land_dy"] - r["collar_dy"]),
        ],
    )
    track(
        760,
        51,
        54.9,
        [51, 52, 53, 54, 54.9],
        rows,
        [
            (CYAN, lambda r: r["wheel_dx"] - r["land_dx"]),
            (GOLD, lambda r: r["x"] - r["land_dx"]),
        ],
    )
    label(
        57,
        614,
        "Movie time in clip 1641702. Both views use nearby terrain as a reference. The shaft is partly hidden during the rise.",
        19,
        FAINT,
    )
    rule(57, 648, 1300, 648)
    label(57, 700, "Five seconds on the seismic tape", 27, INK, True)
    label(57, 747, "Median short-period change in digital counts.", 21, FAINT)
    label(57, 782, "Each pair uses the same clock adjustment", 21, FAINT)
    label(57, 812, "for the lean and the lift.", 21, FAINT)
    for x, color, name in [(65, CYAN, "Lean"), (198, GOLD, "Joint lift")]:
        dot(x, 864, 7, color)
        label(x + 16, 871, name, 21, color, True)
    for i, r in enumerate(trials):
        x = 660 + 95 * i
        lean, lift = float(r["lean"]), float(r["lift"])
        rule(x, 879 - lean * 1.45, x, 879 - lift * 1.45, FAINT, 2)
        for value, color, dy in [(lean, CYAN, 28), (lift, GOLD, -16)]:
            y = 879 - value * 1.45
            dot(x, y, 7, color)
            label(x, y + dy, f"{value:.0f}", 19, color, True, "middle")
        label(x, 890, f"+{r['offset']} s", 19, FAINT, align="middle")
    label(945, 929, "Seconds added to movie time after 09:51:00 UTC", 19, FAINT, align="middle")
    OUT.append("</svg>")
    (HERE / "posture.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
