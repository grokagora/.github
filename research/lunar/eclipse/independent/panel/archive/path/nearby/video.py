"""Measure the movement of the bright upper suit in each ten-second TV excerpt."""

import csv
import hashlib
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CLIPS = [
    (
        "1473326",
        HERE / ".raw/1473326.mpg",
        163.7,
        "f7fb521c8ffc971fc3033e1fd717197560c193e5044549a73842588472b2c27e",
    ),
    (
        "1475315",
        HERE.parent / ".raw/a15v.1475315.mpg",
        121.5,
        "f78ffeae13dcf39cc80fed0d35b932c74484376145ff703435c5826831c58aea",
    ),
]


def frames(clip, path, center, digest):
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        url = f"https://apollojournals.org/alsj/a15/a15v.{clip}.mpg"
        subprocess.run(["curl", "-fsSL", "--retry", "3", url, "-o", path], check=True)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{path.name} changed")
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            path,
            "-ss",
            str(center - 7),
            "-t",
            "14",
            "-vf",
            "fps=4",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    return np.frombuffer(raw, dtype=np.uint8).reshape(56, 240, 352)[:, :80]


def measure():
    for clip, path, center, digest in CLIPS:
        images = frames(clip, path, center, digest)
        for threshold in (100, 120, 150):
            x = np.array([np.median(np.nonzero(im > threshold)[1]) for im in images])
            if not np.isfinite(x).all():
                raise ValueError(f"No bright pixels in {clip}")
            for shift in range(-2, 3):
                start = 4 * (shift + 2)
                section = x[start : start + 40]
                yield [clip, center, shift, threshold, section.min(), section.max(), np.ptp(section)]


if __name__ == "__main__":
    rows = list(measure())
    with (HERE / "television.csv").open("w") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(["clip", "center_sec", "shift_sec", "threshold", "min_x", "max_x", "span_px"])
        out.writerows(rows)
