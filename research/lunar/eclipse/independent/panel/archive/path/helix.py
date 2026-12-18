"""Measure the apparent antenna shift in the Apollo 15 return-visit TV shot."""

import argparse
import csv
import hashlib
import io
import subprocess
from datetime import datetime
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
URL = "https://apollojournals.org/alsj/a15/a15v.1475315.mpg"
SHA = "f78ffeae13dcf39cc80fed0d35b932c74484376145ff703435c5826831c58aea"
BASE = datetime.fromisoformat("1971-08-01T17:27:13.500")
BANDS = {
    "upper": (188, 218, 18, 33),
    "middle": (193, 224, 36, 51),
    "collar": (201, 231, 56, 65),
    "roof": (232, 261, 98, 104),
    "mast": (198, 225, 123, 138),
}
WINDOWS = {"before": 96.8, "shift": 98.8, "after": 100.8, "second": 108.8}


def frames(movie):
    if not movie.exists() and movie == HERE / ".raw" / "a15v.1475315.mpg":
        movie.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-fsSL", "--max-time", "120", URL, "-o", str(movie)], check=True)
    if hashlib.sha256(movie.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check movie digest")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(movie),
            "-vf",
            "fps=10,trim=start_frame=915:end_frame=1190,setpts=PTS-STARTPTS,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    size = 352 * 240
    if len(raw) != 275 * size:
        raise ValueError("Check video dimensions and timing")
    for n in range(275):
        yield (915 + n + 0.5) / 10, raw[n * size : (n + 1) * size]


def measure(image, method):
    edges = []
    joins = 0
    for name, (left, right, top, bottom) in BANDS.items():
        positions = []
        for y in range(top, bottom):
            row = image[y * 352 : (y + 1) * 352]
            if method == "gradient":
                edge = max(range(left, right), key=lambda x: row[x - 2] - row[x + 2])
            else:
                edge = next((x for x in reversed(range(left, right)) if row[x] > method), None)
                if edge is None:
                    continue
                if name == "upper" and min(row[edge - 11 : edge + 1]) > method:
                    joins += 1
            positions.append(edge)
        if len(positions) < (bottom - top) / 2:
            raise ValueError(f"Sparse {name} with method {method}")
        edges.append(median(positions))
    tip = image[17 * 352 : 18 * 352]
    return [*edges, edges[0] - edges[-1], joins if method != "gradient" else "", tip[198], tip[203]]


def summarize(series, method):
    for name, start in WINDOWS.items():
        values = [r[1:] for r in series if start <= r[0] < start + 1.2]
        if len(values) != 12:
            raise ValueError("Missing TV samples")
        yield [method, name, start, *[median(v) if v[0] != "" else "" for v in zip(*values)]]


def native(movie):
    size = 352 * 240
    for name, start in WINDOWS.items():
        raw = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(movie),
                "-ss",
                str(start),
                "-t",
                "1.2",
                "-fps_mode",
                "passthrough",
                "-pix_fmt",
                "gray",
                "-f",
                "rawvideo",
                "-",
            ]
        )
        if len(raw) % size or not 34 <= len(raw) // size <= 37:
            raise ValueError(f"Check native frame count for {name}")
        values = [measure(raw[i : i + size], 145) for i in range(0, len(raw), size)]
        yield [name, start, len(values), *[median(v) for v in zip(*values)]]


def telemetry():
    with (HERE / "probes" / "readings.csv").open() as fp:
        for row in csv.DictReader(fp):
            t = (datetime.fromisoformat(row["utc"]) - BASE).total_seconds()
            if 91.5 <= t < 119 and (row["rejection"] or row["slot"] in ("26", "27", "30", "41")):
                yield [row["utc"], t, row["slot"], row["count"], row["rejection"]]


def save(file, header, rows, check):
    fp = io.StringIO()
    writer = csv.writer(fp, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    data = fp.getvalue().encode()
    path = HERE / file
    if not check:
        path.write_bytes(data)
    elif data != path.read_bytes():
        raise ValueError(f"Replay differs from {file}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--movie", type=Path, default=HERE / ".raw" / "a15v.1475315.mpg")
    args = parser.parse_args()
    images = list(frames(args.movie))
    header = "upper middle collar roof mast upper_minus_mast joined_rows gray_198_17 gray_203_17"
    summary = []
    for method in (115, 145, 175, "gradient"):
        series = [[t, *measure(frame, method)] for t, frame in images]
        summary.extend(summarize(series, method))
        if method == 145:
            save("helix.csv", "clip_s " + header, series, args.check)
    save("helix_windows.csv", "method window clip_start_s " + header, summary, args.check)
    save("helix_native.csv", "window clip_start_s frames " + header, native(args.movie), args.check)
    save("helix_clock.csv", "utc clip_s slot count rejection", telemetry(), args.check)


if __name__ == "__main__":
    main()
