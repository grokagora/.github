"""Show the trial-speed comparison and the independent frequency-shape check."""

import sys
from pathlib import Path

from ground_plot import AMBER, GREEN, line, table, text

HERE = Path(__file__).parent
BLUE = "#486789"
GRAY = "#a49e88"


def frame(title, description, height):
    yield f'<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="{height}" viewBox="0 0 1320 {height}" role="img" aria-labelledby="title desc">'
    yield f'<title id="title">{title}</title><desc id="desc">{description}</desc>'
    yield '<rect width="100%" height="100%" fill="#fff8eb"/>'
    yield text(
        58, 53, "G R O K A G O R A     /     A P O L L O     ·     L U N A R   S E I S M O L O G Y", 18
    )
    yield text(56, 117, title, 47, font="Georgia,serif")


def key(x, y, color, label):
    yield line([(x, y - 7), (x + 40, y - 7)], color, 4)
    yield text(x + 53, y, label, 21, color=color if color != GRAY else "#675f54")


def speeds():
    yield from frame(
        "The eclipse signal fit the spacing of the sensors",
        "Two eclipses show peaks near 40 meters per second. Four comparison curves are lower.",
        820,
    )
    yield text(
        58,
        161,
        "Apollo 17   /   For each trial speed, we checked the expected travel time between all six pairs.",
        24,
    )
    yield from key(109, 223, GREEN, "Nov 6, 1976 eclipse")
    yield from key(490, 223, AMBER, "Apr 4, 1977 eclipse")
    yield from key(879, 223, GRAY, "Four other full moons")
    records = [r for r in table("shadow_speed_scan.csv") if r["screen"] == "none"]

    def x(v):
        return 151 + 23.7 * (v - 25)

    def y(z):
        return 493 - 74000 * z

    yield text(151, 281, "Change in delayed match", 20)
    for i in range(-1, 3):
        t = y(i / 1000)
        yield line([(151, t), (1218, t)], "#809683" if i == 0 else "#d7d9c9", 1.3)
        yield text(134, t + 7, f"{i / 1000:.3f}", 19, "end")
    for v in range(25, 71, 5):
        yield text(x(v), 660, str(v), 19, "middle")
    yield text(683, 700, "Trial speed in meters per second", 22, "middle")
    dates = {"1976-11-06": GREEN, "1977-04-04": AMBER}
    for date in sorted({r["moon"] for r in records}, key=lambda k: (k in dates, k)):
        values = [(float(r["mps"]), float(r["change"])) for r in records if r["moon"] == date]
        color = dates.get(date, GRAY)
        yield line([(x(v), y(t)) for v, t in values], color, 3.8 if date in dates else 1.9)
        if date in dates:
            v, t = max(values, key=lambda pair: pair[1])
            yield f'<circle cx="{x(v)}" cy="{y(t)}" r="6" fill="{color}"/>'
            dx = 31 if color == GREEN else -32
            yield line([(x(v), y(t)), (x(v) + dx, y(t) - 21)], color, 1.5)
            yield text(x(v) + dx, y(t) - 29, f"{v:.1f}", 22, "middle", color)
    yield text(
        58,
        745,
        "We compared the middle four hours with the surrounding hours, matching the time spent recording.",
        21,
    )
    yield text(
        58,
        781,
        "The peaks show which travel times fit best. Equipment and ground sources can both produce waves.",
        21,
    )
    yield "</svg>"


def shapes():
    yield from frame(
        "The February rise lacks a strong 8–10 Hz peak",
        "The seasonal spectrum has less power above 8 Hz than expected from scaling up thermal events.",
        822,
    )
    yield text(
        58,
        163,
        "Apollo 15   /   Each curve is scaled to the same total increase between 3 and 8 Hz.",
        24,
    )
    yield from key(85, 221, GREEN, "Seasonal change, 1975–77")
    yield from key(497, 221, AMBER, "Candidate rock or soil events")
    yield from key(946, 221, BLUE, "Module candidates, type 1")

    def x(v):
        return 128 + 157 * (v - 3)

    def y(z):
        return 580 - 6200 * z

    yield f'<rect x="{x(8)}" y="289" width="314" height="339" fill="#efe9d4"/>'
    yield text(128, 269, "Band power change in squared digital counts", 20)
    yield text(x(9), 327, "8–10 Hz", 23, "middle")
    for i in range(5):
        t = y(i / 100)
        yield line([(128, t), (1227, t)], "#849a8b" if i == 0 else "#d4d7c6", 1.2)
        yield text(110, t + 6, f"{i / 100:.2f}", 19, "end")
    profiles = {(r["source"], r["method"]): r for r in table("stress_profiles.csv")}
    target = sum(float(profiles["late", "season"][f"hz{i}"]) for i in range(30, 80, 5))
    for k, color in ((("1", "mean"), BLUE), (("5", "mean"), AMBER), (("late", "season"), GREEN)):
        vals = [float(profiles[k][f"hz{i}"]) for i in range(30, 100, 5)]
        points = [(x(3.25 + j * 0.5), y(v * target / sum(vals[:10]))) for j, v in enumerate(vals)]
        yield line(points, color, 4)
        for t, h in points:
            yield f'<circle cx="{t}" cy="{h}" r="5.5" fill="{color}"/>'
    for i in range(3, 11):
        yield text(x(i), 661, f"{i} Hz", 19, "middle")
    yield text(
        58,
        735,
        "At 8–10 Hz the seasonal increase was about one eighth of the amount predicted by the rock or soil comparison.",
        21,
    )
    yield text(
        58,
        775,
        "Catalog labels are possible origins. The test only addresses fainter events with the same frequency mix.",
        21,
    )
    yield "</svg>"


if __name__ == "__main__":
    for filename, chart in (("shadow_speed.svg", speeds), ("stress.svg", shapes)):
        path = HERE / filename
        result = "\n".join(chart()) + "\n"
        if "--check" in sys.argv:
            if path.read_text() != result:
                raise ValueError(filename)
        else:
            path.write_text(result)
