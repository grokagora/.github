"""Measure the last pull in TV frames and check the effect of digital clipping."""

import argparse
import csv
import hashlib
import subprocess
import sys

import numpy as np
from motion import HERE, stamp, table
from pause import scan
from pulls_check import BEGIN, END, seismic, series

CLIP = "a15v.1641702.mpg"
SHA = "d9239c4e9d05de6e6ec20f2c2e27d86561a26010fe04a70287bf0cae86104ce3"


def video(check):
    file = HERE / ".raw" / CLIP
    file.parent.mkdir(exist_ok=True)
    if not file.exists():
        url = "https://apollojournals.org/alsj/a15/" + CLIP
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", file, url], check=True)
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check movie version")
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            file,
            "-an",
            "-vf",
            "fps=10,trim=start=50:end=51.6,setpts=PTS-STARTPTS,format=gray",
            "-f",
            "rawvideo",
            "-",
        ]
    )
    rows = []
    for i, frame in enumerate(np.frombuffer(data, np.uint8).reshape(16, 240, 352)):
        for threshold in (150, 173, 195):
            row = [50 + i / 10, threshold]
            for x1, x2, y1, y2 in [(106, 170, 15, 88), (218, 253, 129, 160)]:
                y, _ = np.nonzero(frame[y1:y2, x1:x2] > threshold)
                row.extend([len(y), np.median(y) + y1 if len(y) else ""])
            rows.append(row)
    table(rows, "rise.csv", "video_s threshold active_n active_y reference_n reference_y", check)


def recording(source, check):
    t, sp, _ = series(source)
    _, metrics = seismic(source)
    seconds = t - (9 * 3600 + 51 * 60)
    rails = np.any((sp == 0) | (sp == 1023), axis=1)
    rows = [
        [round(seconds[i], 3), round(metrics["SP"][i], 4), round(metrics["LP"][i], 4), int(rails[i])]
        for i in np.flatnonzero((seconds >= 44) & (seconds < 64))
    ]
    table(rows, "release.csv", "s_after_095100 sp lp limit", check)
    for a in range(44, 64, 5):
        print(a, round(np.median(metrics["SP"][(seconds >= a) & (seconds < a + 5)]), 3))
    posture = []
    for offset in range(1, 8):
        for width in (5, 10):
            # The two actions start in movie seconds 35 and 50. Keep a common clock offset.
            starts = np.array([35, 50]) + offset
            for name, values in [*metrics.items(), ("SP_trim", np.where(rails, np.nan, metrics["SP"]))]:
                scores, n = scan(seconds, values, starts, width, 0.8)
                if not np.all(np.isfinite(scores)):
                    raise ValueError(f"Check frame coverage at {starts}")
                posture.append([offset, width, name, *n, *np.round(scores, 4)])
    table(posture, "posture.csv", "offset seconds channel lean_n lift_n lean lift", check)
    grid = np.arange(BEGIN, END - 9)
    with (HERE / "voice.csv").open() as fp:
        lines = list(csv.DictReader(fp))
    starts = np.array(
        [3600 * h + 60 * m + s for h, m, s in (map(int, r["utc"].split(":")) for r in lines)]
    )
    counts = np.array([r["counting"] == "1" for r in lines])
    scores = []
    for rule, v in [("all", metrics["SP"]), ("no_limits", np.where(rails, np.nan, metrics["SP"]))]:
        y, _ = scan(t, v, grid, 10, 0.8)
        if not np.isfinite(y).all():
            raise ValueError("Coverage")
        calls = y[starts - BEGIN]
        best = grid[np.argmax(y)]
        med = np.median(calls[~counts])
        scores.append(
            [
                rule,
                np.isnan(v).sum(),
                len(y),
                stamp(best),
                round(y.max(), 4),
                int((y > y[9 * 3600 + 47 * 60 + 44 - BEGIN]).sum() + 1),
                round(np.median(calls[counts]), 4),
                round(med, 4),
                int((calls[counts] > med).sum()),
            ]
        )
    table(
        scores,
        "limits.csv",
        "rule dropped_frames windows peak_utc max_sp rank_094744 count_median other_median above_other_median",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    sys.path.insert(0, str(HERE.parents[1]))
    with (HERE.parent / "ignitions.csv").open() as fp:
        source = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    video(check)
    recording(source, check)
