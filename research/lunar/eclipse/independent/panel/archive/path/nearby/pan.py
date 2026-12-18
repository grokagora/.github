# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Repeat the crew comparison with matching camera-motion restrictions."""

import argparse
import csv
import subprocess
import sys
from itertools import pairwise
from pathlib import Path

import numpy as np
from motion import HERE, table
from pause import scan
from pulls_check import seismic
from sight import video

# Start seconds after 09:43 UTC and usable playback duration. Skip damaged MPEG tails.
CLIPS = [(1640943, 44, 190), (1641251, 231, 154), (1641519, 378, 105), (1641702, 484, 67)]
ORIGIN = 9 * 3600 + 43 * 60
Y, X = np.mgrid[35:220:48, 35:315:80].reshape(2, -1)


def displacement(a, b):
    # Tile starts are offset by 12 inside larger search patches.
    ref = np.lib.stride_tricks.sliding_window_view(a, (22, 22))[Y, X]
    refs = ref - ref.mean(axis=(1, 2), keepdims=True)
    boxes = np.lib.stride_tricks.sliding_window_view(b, (46, 46))[Y - 12, X - 12]

    def total(q):
        s = np.pad(q.cumsum(1).cumsum(2), ((0, 0), (1, 0), (1, 0)))
        return s[:, 22:, 22:] - s[:, 22:, :-22] - s[:, :-22, 22:] + s[:, :-22, :-22]

    scale = (refs * refs).sum((1, 2))
    variance = np.maximum(total(boxes * boxes) - total(boxes) ** 2 / 484, 0)
    denom = np.sqrt(scale[:, None, None] * variance)
    windows = np.lib.stride_tricks.sliding_window_view(boxes, (22, 22), axis=(1, 2))
    scores = np.einsum("ijklm,ilm->ijk", windows, refs) / np.maximum(denom, 1)
    scores[(variance < 484 * 25) | (scale[:, None, None] < 484 * 25)] = 0
    points = scores.reshape(len(X), -1)
    best = points.max(axis=1) >= 0.65
    if best.sum() < 3:
        return -1
    moves = np.array(np.divmod(points[best].argmax(axis=1), 25)).T - 12
    center = np.median(moves, axis=0)
    good = np.max(abs(moves - center), axis=1) <= 1
    if good.sum() < 3:
        return -1
    return int(np.max(abs(np.median(moves[good], axis=0))) >= 3)


def camera(cache):
    cache.mkdir(parents=True, exist_ok=True)
    clips = {}
    for code, start, duration in CLIPS:
        path = video(cache, f"a15v.{code}.mpg", False)
        data = subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-t",
                str(duration),
                "-i",
                path,
                "-an",
                "-vf",
                "fps=4,format=gray",
                "-f",
                "rawvideo",
                "-",
            ]
        )
        frames = np.frombuffer(data, np.uint8).reshape(-1, 240, 352)
        clips[start] = np.array(
            [displacement(a.astype(float), b.astype(float)) for a, b in pairwise(frames)]
        )
    return clips


def classify(clips, t, width):
    for start, flags in reversed(clips.items()):
        i = (t - start) * 4
        if i < 0 or i + width * 4 > len(flags):
            continue
        chunk = flags[i : i + width * 4]
        moving = int((chunk == 1).sum())
        unresolved = int((chunk < 0).sum())
        return (
            "unknown" if unresolved else "moving" if moving else "still",
            start,
            i // 4,
            moving,
            unresolved,
        )
    return ("unknown", "", "", "", "")


def contrast(values, labels, used):
    x, y = values[used & labels], values[used & ~labels]
    wins = (x[:, None] > y) + 0.5 * (x[:, None] == y)
    stats = [round(np.median(z), 3) if z.size else "" for z in [x, y]]
    return [len(x), len(y), *stats, round(wins.mean(), 4) if wins.size else ""]


def main(archive, cache, check):
    clips = camera(cache)
    sys.path.insert(0, str(archive))
    with (archive / "path" / "ignitions.csv").open() as fp:
        source = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    with (HERE / "voice.csv").open() as fp:
        turns = list(csv.DictReader(fp))
    labels = np.array([r["counting"] == "1" for r in turns])
    times = np.array(
        [sum(int(z) * m for z, m in zip(r["utc"].split(":"), [3600, 60, 1])) for r in turns]
    )
    t, metrics = seismic(source)
    rows = []
    summary = []
    for width, offset in ((10, 0), (5, 0), (5, 5)):
        values, _ = scan(t, metrics["SP"], times + offset, width, 0.8)
        if not np.all(np.isfinite(values)):
            raise ValueError("Seismic coverage")
        stable = np.ones(len(times), dtype=bool)
        aligned = {}
        for shift in (0, -2, 2):
            result = [classify(clips, s - ORIGIN + shift + offset, width) for s in times]
            states = np.array([r[0] for r in result])
            stable &= states == "still"
            aligned[shift] = result
            for group in ("still", "moving", "known", "unknown"):
                used = states != "unknown" if group == "known" else states == group
                summary.append([width, offset, shift, group, *contrast(values, labels, used)])
        for i, (r, value) in enumerate(zip(turns, values)):
            rows.append(
                [
                    r["utc"],
                    r["counting"],
                    width,
                    offset,
                    round(value, 3),
                    *aligned[0][i],
                    aligned[-2][i][0],
                    aligned[2][i][0],
                ]
            )
        summary.append([width, offset, "", "always_still", *contrast(values, labels, stable)])
    table(
        rows,
        "pan.csv",
        "utc counting width offset_s sp state clip_start_s video_s moving_steps unknown_steps minus2 plus2",
        check,
    )
    table(
        summary,
        "pan_scores.csv",
        "width offset_s shift_s state counts others median_count median_other fraction",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    main(args.archive.resolve(), args.cache, args.check)
