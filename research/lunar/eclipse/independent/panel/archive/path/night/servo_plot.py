"""Draw the November feedback and the measured short-period changes on the same time axis."""

import csv
import sys
from datetime import datetime, timedelta
from math import sqrt
from pathlib import Path
from statistics import mean

HERE = Path(__file__).parent
START = datetime(1975, 11, 16, 16, 58, 14, 783000)
STOP = datetime(1975, 11, 16, 18, 2, 58, 629000)


def position(t):
    return 125 + 1130 * (t - START) / (STOP - START)


def height(v):
    return 364 - 166 * v / 1023


def draw():
    x, signal = [], []
    with (HERE / "leveling_position.csv").open() as f:
        for r in csv.DictReader(f):
            t = datetime.fromisoformat(r["frame_utc"])
            if not START <= t < STOP:
                continue
            if r["dl4_x"]:
                x.append((position(t + timedelta(seconds=34 / 106)), height(int(r["dl4_x"]))))
            signal.append((position(t), float(r["rms"])))
    curve = []
    for i in range(0, len(signal), 8):
        chunk = signal[i : i + 8]
        level = sqrt(mean(y * y for _, y in chunk))
        curve.append((mean(t for t, _ in chunk), 615 - level * 4))

    yield '<svg xmlns="http://www.w3.org/2000/svg" width="1320" height="760" viewBox="0 0 1320 760" role="img" aria-labelledby="title desc">'
    yield '<title id="title">The pulse train went quiet four times</title>'
    yield '<desc id="desc">The X leveling reading rose through the same range in each pause, then the short-period disturbance returned. The rapid downward crossings were loud.</desc>'
    yield '<rect width="100%" height="100%" fill="#fff8eb"/>'
    yield '<g font-family="Arial,sans-serif" fill="#103f3d" font-size="21">'
    yield '<text x="69" y="61" font-size="46" font-family="Georgia,serif">The pulse train went quiet four times</text>'
    yield '<text x="71" y="103" font-size="23">Apollo 15  ·  16 November 1975 UTC  ·  Each shaded pause lasted just under two minutes.</text>'
    yield f'<rect x="125" y="{height(617):.2f}" width="1130" height="{height(406) - height(617):.2f}" fill="#dbe7db"/>'
    with (HERE / "leveling_pauses.csv").open() as f:
        for row in csv.DictReader(f):
            a, b = [position(datetime.fromisoformat(row[k])) for k in ("last_utc", "first_utc")]
            yield f'<rect x="{a:.2f}" y="182" width="{b - a:.2f}" height="437" fill="#f3cf96" opacity=".8"/>'
            yield f'<text x="{(a + b) / 2:.2f}" y="167" text-anchor="middle" fill="#924c1f">{float(row["seconds"]):.0f} s</text>'
    yield '<text x="70" y="161" font-weight="bold">X feedback</text>'
    yield '<text x="70" y="419" font-weight="bold">Short-period changes</text>'
    yield '<text x="1255" y="419" text-anchor="end">RMS in counts  ·  4.8 s bins</text>'
    for value, y in [(1023, 198), (512, height(512)), (0, 364), (40, 455), (20, 535), (0, 615)]:
        yield f'<path d="M125 {y:.2f}H1255" stroke="#103f3d" opacity=".18"/>'
        yield f'<text x="107" y="{y + 7:.2f}" text-anchor="end">{value}</text>'
    for data, color in [(x, "#103f3d"), (curve, "#a25e21")]:
        points = " ".join(f"{u:.2f},{v:.2f}" for u, v in data)
        yield f'<polyline points="{points}" stroke="{color}" stroke-width="2.7" fill="none" stroke-linejoin="round"/>'
    for k in range(7):
        stamp = START.replace(hour=17, minute=0, second=0, microsecond=0) + timedelta(minutes=10 * k)
        yield f'<text x="{position(stamp):.2f}" y="656" text-anchor="middle">{stamp:%H:%M}</text>'
    yield '<rect x="70" y="697" width="31" height="20" fill="#dbe7db"/>'
    yield '<text x="117" y="714">The green band marks Mission Control’s target range for switching off X during setup.</text>'
    yield "</g></svg>"


if __name__ == "__main__":
    path = HERE / "servo.svg"
    chart = "\n".join(draw()) + "\n"
    if "--check" in sys.argv:
        if path.read_text() != chart:
            raise ValueError(f"{path.name} changed")
    else:
        path.write_text(chart)
