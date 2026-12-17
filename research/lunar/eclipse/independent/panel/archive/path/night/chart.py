"""Plot native samples and their calendar contrasts without fitting a curve."""

import csv
import sys
from datetime import datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from plot import BG, CYAN, FAINT, GOLD, INK, OUT, dot, label, rule

START = datetime(1971, 8, 1)


def position(t):
    return 125 + (t - START).total_seconds() / 86400 * 0.546


def height(y):
    return 547 - (y - 0.45) * 960


def shade(lo, hi, color):
    x = position(lo)
    w = position(hi) - x
    OUT.append(f'<rect x="{x:.1f}" width="{w:.1f}" y="234" height="313" fill="{color}" opacity=".085"/>')


def draw(data):
    OUT.extend(
        [
            (
                '<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="872" viewBox="0 0 1400 872" '
                'font-family="Arial, Helvetica, sans-serif" role="img" aria-labelledby="title description">'
            ),
            '<title id="title">An annual pattern in the Apollo 15 seismometer</title>',
            (
                '<desc id="description">Native short-period counts varied more around February. The rise '
                "over August to October of the previous year ranges from 0.1 to 14.1 percent.</desc>"
            ),
            f'<rect width="1400" height="872" fill="{BG}"/>',
        ]
    )
    label(51, 49, "APOLLO 15     /     HADLEY     /     1971–1977", 20, CYAN, True)
    label(1349, 49, "GROKAGORA     /     LUNAR ARCHIVE", 18, FAINT, True, "end")
    label(49, 109, "A yearly rhythm in 76 lunar midnights", 51, INK, True)
    label(
        51,
        152,
        "The Apollo 15 seismometer tended to record larger fluctuations around February.",
        26,
        FAINT,
    )
    rule(51, 177, 1349, 177)
    label(51, 214, "Typical change between adjacent readings  /  digital counts", 20, INK, True)
    for x, color, msg in [(858, CYAN, "Aug–Oct"), (1020, GOLD, "Jan–Mar"), (1184, INK, "Other months")]:
        dot(x, 207, 7, color)
        label(x + 17, 214, msg, 19, FAINT)
    for i in range(7):
        y = 0.45 + i * 0.05
        rule(125, height(y), 1344, height(y))
        label(101, height(y) + 6, f"{y:.2f}", 18, FAINT, align="end")
    for year in range(1971, 1978):
        if year < 1977:
            shade(datetime(year, 8, 1), datetime(year, 11, 1), CYAN)
        if year > 1971:
            shade(datetime(year, 1, 1), datetime(year, 4, 1), GOLD)
        x = max(position(datetime(year, 1, 1)), 125)
        label(x, 580, year, 18, FAINT, True)
        rule(x, 234, x, 547)
    for t, score in data:
        color = CYAN if 8 <= t.month <= 10 else GOLD if t.month <= 3 else INK
        OUT.append(f"<g><title>{t:%Y-%m-%d} UTC, {score:.5f} counts</title>")
        dot(position(t), height(score), 6.5 if color != INK else 4.5, color)
        OUT.append("</g>")
    label(51, 634, "January–March compared with the previous August–October", 23, INK, True)
    for year in range(1971, 1977):
        x = 68 + 222 * (year - 1971)
        early = median(v for t, v in data if t.year == year and 8 <= t.month <= 10)
        late = median(v for t, v in data if t.year == year + 1 and t.month <= 3)
        label(x, 682, f"{year} / {year + 1}", 20, FAINT)
        label(x, 724, f"{100 * (late / early - 1):+.1f}%", 33, GOLD, True)
    rule(51, 757, 1349, 757)
    label(
        51,
        801,
        "One six-hour recording per lunar night. The last seasonal pair was nearly tied.",
        24,
        INK,
        True,
    )
    label(
        51,
        839,
        "The pattern survives without clock interpolation. Its origin in the ground or the instrument is unresolved.",
        21,
        FAINT,
    )
    OUT.append("</svg>")
    (HERE / "season.svg").write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    with (HERE / "midnights.csv").open() as fp:
        draw(
            [
                (datetime.fromisoformat(r["utc"]), float(r["median_rms"]))
                for r in csv.DictReader(fp)
                if int(r["blocks"]) >= 1080
            ]
        )
