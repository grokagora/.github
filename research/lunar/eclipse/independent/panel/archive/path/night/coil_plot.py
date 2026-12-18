"""Show matched February contrasts in the ambient records and driven steps."""

import sys
from pathlib import Path

from ground_plot import AMBER, GREEN, line, table, text

HERE = Path(__file__).parent


def results():
    for source, key, label in (
        ("coil_scores.csv", "main", "Midnight   ·   75 nights"),
        ("ground_joint.csv", "all", "After known events were cut   ·   67 nights"),
    ):
        row = next(r for r in table(source) if r["sample"] == key)
        yield (
            label,
            [
                [float(row[f"{kind}_{v}"]) for v in ("pct", "lo", "hi")]
                for kind in ("ambient", "coil", "residual")
            ],
        )
    near = {r["outcome"]: r for r in table("coil_neighbor_fits.csv") if r["sample"] == "main"}
    yield (
        "Minutes around each self-test   ·   75 nights",
        [[float(near[k][v]) for v in ("feb_pct", "low", "high")] for k in ("mid", "step", "relative")],
    )


def chart():
    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="836" viewBox="0 0 1320 836" role="img" aria-labelledby="title desc">'
    yield '<title id="title">Apollo 15’s 3–8 Hz background and calibration response</title>'
    yield '<desc id="desc">The midnight background rose 28.6 percent toward February. Calibration power changed by minus 2.6 percent. Around the tests, uncertainty in their relative change includes zero.</desc>'
    yield '<rect width="100%" height="100%" fill="#fff8eb"/>'
    yield text(58, 54, "G R O K A G O R A     /     A P O L L O   1 5     ·     1 9 7 1 – 7 7", 18)
    yield text(55, 119, "Apollo 15 could test its own seismometer", 53, font="Georgia,serif")
    yield text(58, 164, "Fitted change in recorded 3–8 Hz power from August to February", 26)

    def x(p):
        return 458 + 12.1 * p

    for p in range(-10, 61, 10):
        yield line([(x(p), 231), (x(p), 705)], "#859b8c" if not p else "#d7d9c9", 2.2 if not p else 1.1)
        yield text(x(p), 215, f"{p}%", 20, "middle")
    for j, (label, rows) in enumerate(results()):
        top = 263 + 156 * j
        yield f'<rect x="56" y="{top - 24}" width="1198" height="34" fill="#eeeada"/>'
        yield text(68, top, label, 22)
        for k, (kind, color, (est, low, high)) in enumerate(
            zip(
                ("Background", "Calibration", "Background / calibration"),
                (GREEN, AMBER, "#4c6879"),
                rows,
                strict=True,
            )
        ):
            y = top + 38 + k * 36
            yield text(68, y + 7, kind, 20, color=color)
            yield line([(x(low), y), (x(high), y)], color, 2.4)
            for p in (low, high):
                yield line([(x(p), y - 6), (x(p), y + 6)], color, 2)
            yield f'<circle cx="{x(est)}" cy="{y}" r="7" fill="{color}"/>'
            yield text(1250, y + 7, f"{est:+.1f}%", 21, "end", color)
    yield text(
        58,
        760,
        "Lines show the middle 95% of resampled estimates. The three comparisons share many of the same nights.",
        21,
    )
    yield text(
        58,
        797,
        "Calibration moved the sensor’s internal mass. The recordings alone cannot tell us how much the ground moved.",
        21,
    )
    yield "</svg>"


if __name__ == "__main__":
    path = HERE / "coil.svg"
    svg = "\n".join(chart()) + "\n"
    if "--check" in sys.argv:
        if path.read_text() != svg:
            raise ValueError(f"{path.name} changed")
    else:
        path.write_text(svg)
