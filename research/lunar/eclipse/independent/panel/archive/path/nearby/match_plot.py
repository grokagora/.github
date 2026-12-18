"""Show all counting starts, including those without a long-period match."""

import csv
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, RED, dot, label, rule


def draw():
    with (HERE / "match.csv").open() as fp:
        data = [r for r in csv.DictReader(fp) if r["factor"] == "1.25"]
    OUT.extend(
        [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="920" viewBox="0 0 1360 920" font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">',
            '<title id="title">How much stronger was the shaking during a count?</title>',
            '<desc id="description">Short-period readings exceeded the matched median in eight of eight comparisons after release and eight of nine during recovery. Missing matches are marked.</desc>',
            f'<rect width="100%" height="100%" fill="{BG}"/>',
        ]
    )
    label(54, 53, "APOLLO 15    /    2 AUGUST 1971    /    CORE EXTRACTION", 20, CYAN, True)
    label(52, 118, "How much stronger was the shaking during a count?", 47, INK, True)
    label(
        54,
        165,
        "Each comparison holds motion on three long-period axes roughly equal. Bars show the short-period difference.",
        23,
        FAINT,
    )
    label(54, 232, "Call, UTC", 22, FAINT)
    for left, pool, name, color in [
        (218, "after", "After the core came free", CYAN),
        (792, "speech", "Other calls during extraction", GOLD),
    ]:
        rows = [r for r in data if r["pool"] == pool]
        label(left, 232, name, 26, color, True)
        values = [float(r["ratio"]) for r in rows if r["ratio"]]
        label(
            left, 271, f"{len(values)} of 12 matched     /     Median {median(values) - 1:+.0%}", 22, INK
        )
        zero = left + 60
        for tick in (0, 1, 2):
            x = zero + tick * 184
            rule(x, 310, x, 812, FAINT if tick == 0 else "#324452", 1.5)
            label(x, 303, ["Equal", "+100%", "+200%"][tick], 18, FAINT, align="middle")
        for i, row in enumerate(rows):
            y = 332 + 42 * i
            if pool == "after":
                label(54, y + 7, row["utc"], 21, INK)
                if i < 11:
                    rule(54, y + 21, 1306, y + 21)
            if not row["ratio"]:
                label(zero + 14, y + 6, "No match", 19, FAINT)
                continue
            delta = float(row["ratio"]) - 1
            x = zero + 184 * delta
            tint = color if delta >= 0 else RED
            rule(zero, y, x, y, tint, 6)
            dot(x, y, 7, tint)
            label(max(x, zero) + 15, y + 7, f"{delta:+.0%}", 20, tint, True)
    rule(54, 830, 1306, 830)
    label(
        54,
        866,
        "Ten seconds per call. Some windows overlap. A comparison can serve more than one count.",
        21,
        FAINT,
    )
    label(
        54,
        896,
        "An excess could come from the stem, the crew pushing against the ground, or both.",
        21,
        INK,
        True,
    )
    OUT.append("</svg>")
    (HERE / "match.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    draw()
