"""Measure movement of the exposed bar between the commander's boots against two terrain patches."""

import argparse
import hashlib
import subprocess

import numpy as np
from motion import HERE, table
from scipy.signal import correlate

CLIP = "a15v.1482841.mpg"
SHA = "2d277a1867d722a18b735aa82486601a958385e2d5639185b1debd0943e9fe37"


def movie():
    file = HERE / ".raw" / CLIP
    file.parent.mkdir(exist_ok=True)
    if not file.exists():
        url = "https://apollojournals.org/alsj/a15/" + CLIP
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", file, url], check=True)
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check movie version")
    filters = "fps=10,trim=start=65:end=85.5,setpts=PTS-STARTPTS,format=gray"
    data = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", file, "-an", "-vf", filters, "-f", "rawvideo", "-"]
    )
    return np.frombuffer(data, np.uint8).reshape(205, 240, 352)


def ground(reference, frame, left, right):
    patch = reference[153:213, left:right].astype(float)
    patch -= patch.mean()
    w = frame[137:229, left - 16 : right + 16].astype(float)
    mask = np.ones_like(patch)
    variance = correlate(w**2, mask, mode="valid") - correlate(w, mask, mode="valid") ** 2 / patch.size
    corr = correlate(w, patch, mode="valid") / (np.linalg.norm(patch) * np.sqrt(variance))
    j, k = np.unravel_index(corr.argmax(), corr.shape)
    return k - 16, j - 16, round(corr[j, k], 4)


def marker(frame, width):
    crop = frame[111:135, 185:218].astype(float)
    light = np.lib.stride_tricks.sliding_window_view(crop, width, axis=1).mean(axis=-1)
    j, k = np.unravel_index(light.argmax(), light.shape)
    return k + 185 + width // 2, j + 111, round(light[j, k], 2)


def replay(check):
    x = movie()
    positions, summary = [], []
    for i, frame in enumerate(x):
        left = ground(x[40], frame, 35, 124)
        right = ground(x[40], frame, 248, 326)
        for width in [5, 7, 9]:
            col, row, level = marker(frame, width)
            positions.append(
                [65 + i / 10, width, *left, *right, col, row, level, row - (left[1] + right[1]) / 2]
            )
    for width in [5, 7, 9]:
        for start, end in [(68.5, 69.7), (70.5, 71.7), (72.5, 74.0)]:
            data = np.array([r for r in positions if r[1] == width and start <= r[0] <= end])
            values = np.median(data, axis=0)
            summary.append(
                [
                    width,
                    start,
                    end,
                    len(data),
                    *values[[9, 3, 6, 11]],
                    data[:, [4, 7]].min(),
                    data[:, 10].min(),
                ]
            )
    table(
        positions,
        "bar.csv",
        "movie_s width left_dx left_dy left_r right_dx right_dy right_r col row gray corrected_row",
        check,
    )
    table(
        summary,
        "bar_stages.csv",
        "width start end n row left_dy right_dy corrected_row min_r min_gray",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
