"""Test whether a shadow from the Apollo 15 heat-flow drill could reach the cells."""

import argparse
import csv
import hashlib
import io
import subprocess
import urllib.request
from datetime import datetime
from math import asin, cos, degrees, hypot, radians, sin
from pathlib import Path
from statistics import median
from struct import iter_unpack

HERE = Path(__file__).resolve().parent
MOVIE = HERE / "nearby" / ".raw" / "1473615.mpg"
URL = "https://apollojournals.org/alsj/a15/a15v.1473615.mpg"
SHA256 = "8d001bae7bc185fae828c9442a0b83c0ea322aa148f17ebb76f8b9fa29f14124"
# Seconds in journal minute 147:36 and start of a one-second audio search.
CUES = [(15, 0.6), (32, 19.4), (35, 21.5), (36, 22.4), (43, 28.6), (49, 35.2), (54, 39.7)]
ORIGIN = datetime(1971, 8, 1, 17, 10)


def read(path):
    with path.open() as fp:
        return list(csv.DictReader(fp))


def decode(movie, *args):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(movie), "-t", "45", *args, "-"])


def alignment(movie):
    pcm = decode(movie, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le")
    bins = [
        sum(x * x for (x,) in iter_unpack("<h", pcm[i : i + 1600])) for i in range(0, len(pcm), 1600)
    ]
    for second, lower in CUES:
        first = round(10 * lower)
        onset = next(i for i in range(first, first + 10) if bins[i] > 800 * 2500**2) / 10
        yield [second, onset, round(second - onset, 1)]


def tracking(movie, start):
    pixels = decode(movie, "-vf", "fps=4,format=gray", "-f", "rawvideo")
    size = 352 * 240
    if len(pixels) != size * 180:
        raise ValueError("Unexpected video dimensions or duration")
    for index in range(88, 172):
        t = (index + 0.5) / 4
        image = pixels[index * size : (index + 1) * size]
        row = [t, round(start + t, 3)]
        for x0, x1, y0, y1, limit in [
            (0, 352, 0, 86, 150),
            (91, 115, 119, 136, 100),
            (171, 203, 157, 175, 150),
        ]:
            active = [x for y in range(y0, y1) for x in range(x0, x1) if image[y * 352 + x] > limit]
            row.extend([len(active), median(active)])
        yield row


def geometry(start):
    solar = [r for r in read(HERE / "sun.csv") if r["site"] == "15"]
    first, following = [r for r in solar if r["utc"][-5:] in ("17:10", "17:11")]
    readings = read(HERE.parent / "traverse" / "hadley-detail.csv")
    scale = 6 * (718 - 474) / 50
    for event in readings:
        if event["channel"] not in ("AX5", "AX6") or int(event["count"]) > 1:
            continue
        time = (datetime.fromisoformat(event["utc"]) - ORIGIN).total_seconds()

        az, el, diameter = [
            float(first[k]) + time / 60 * (float(following[k]) - float(first[k]))
            for k in ("az_deg", "el_deg", "diam_arcsec")
        ]
        radius = diameter / 7200
        edge = az - degrees(asin(sin(radians(radius)) / cos(radians(el))))
        if not 90 < edge < az < 180:
            raise ValueError("Recheck solar disk projection")
        for model, east, north in [
            ("report", 9 * sin(radians(22.5)) - 4.5, 9 * cos(radians(22.5))),
            ("map", (531 - 347) / scale - 4.5, (496 - 314) / scale),
            (
                "adverse",
                8 * sin(radians(45)) - 5 * cos(radians(20)),
                8 * cos(radians(45)) - 5 * sin(radians(20)),
            ),
        ]:
            # The detector offset follows the illustrative roof in geometry.py.
            dx, dy = east + 0.34, north - 0.34
            along = max(0, dx * sin(radians(az)) + dy * cos(radians(az)))
            miss = hypot(dx - along * sin(radians(az)), dy - along * cos(radians(az)))
            yield [
                event["utc"],
                event["channel"],
                event["count"],
                round(time - start, 3),
                round(az, 4),
                round(el, 4),
                round(edge, 4),
                model,
                round(east, 3),
                round(north, 3),
                round(miss, 3),
                round(north - 1, 3),
            ]


def save(name, header, rows, check):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    data = output.getvalue().encode()
    file = HERE / name
    if not check:
        file.write_bytes(data)
    elif data != file.read_bytes():
        raise ValueError(f"{name} differs from replay")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path, default=MOVIE)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.movie.exists() and args.movie == MOVIE:
        with urllib.request.urlopen(URL, timeout=90) as fp:
            data = fp.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Unexpected movie")
        MOVIE.parent.mkdir(parents=True, exist_ok=True)
        MOVIE.write_bytes(data)
    if hashlib.sha256(args.movie.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected movie")
    cues = list(alignment(args.movie))
    start = median(r[2] for r in cues)
    save("borehole_clock.csv", "get_second onset_s start_utc_second", cues, args.check)
    save(
        "borehole_tv.csv",
        "clip_s utc_second suit_n suit_x drill_n drill_x reference_n reference_x",
        tracking(args.movie, start),
        args.check,
    )
    save(
        "borehole.csv",
        "utc cell count clip_s az_deg el_deg min_az_deg layout east_m north_m center_ray_m north_gap_m",
        geometry(start),
        args.check,
    )


if __name__ == "__main__":
    main()
