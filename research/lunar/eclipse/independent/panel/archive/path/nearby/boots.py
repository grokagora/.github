# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare the release with other movements visible in three Apollo 15 TV clips."""

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
from motion import HERE, stamp, table
from pause import scan
from pulls_check import seismic, series
from sight import CLIPS, frames, match, video

ORIGIN = 9 * 3600 + 51 * 60
# Seconds from 09:51:00 UTC to each movie start, from non-count turns.
MOVIES = {
    1641702: (
        4,
        {
            45: "approach",
            50: "release",
            55: "pivot",
            60: "carry",
            120: "step_in",
            125: "handle",
            130: "step_out",
        },
    ),
    1641942: (161, {80: "separate"}),
    1642222: (320, {50: "walk", 70: "pose"}),
}
EXTRA = {
    "a15v.1641942.mpg": "2784e382f2b8f67afb5a2cb2a23ceb84999e1d394b04a33b65c282d224f95a79",
    "a15v.1642222.mpg": "63799bbbca6532b03004c3ef65e6217439bc7e2089111e1920fd2d27701a0384",
}


def span(label, feature, mask, reference, cut, minimum):
    x = [
        np.median(np.where(frame)[1]) - dx
        for frame, dx in zip(mask, reference)
        if frame.sum() >= minimum
    ]
    lo, hi = np.percentile(x, [5, 95])
    return [label, feature, cut, len(x), int(np.ptp(reference)), round(hi - lo, 2)]


def visuals(cache, check):
    cache.mkdir(parents=True, exist_ok=True)
    CLIPS.update(EXTRA)
    rows = []
    split = []
    for code, (_, scenes) in MOVIES.items():
        path = video(cache, f"a15v.{code}.mpg", False)
        for start, label in scenes.items():
            seq = frames(path, start, start + 5)
            if code == 1641702:
                box = (206, 140, 64, 61) if start < 100 else (200, 190, 67, 39)
                ref = np.array([match(seq[25], f, box) for f in seq])
                if ref[:, 2].min() < 0.8:
                    raise ValueError("Check rover registration")
                for cut in (25, 35, 45):
                    rows.append(
                        span(
                            label,
                            "dark_leg_band",
                            seq[:, 136:174, 15:190] < cut,
                            ref[:, 0],
                            cut,
                            532,
                        )
                    )
            elif code == 1642222:
                rock = seq[:, 224:235, 38:270].mean(axis=1).argmax(axis=1)
                for feature, top, bottom in [("suit", 36, 130), ("lower_leg", 151, 204)]:
                    for cut in (180, 185, 190):
                        rows.append(
                            span(label, feature, seq[:, top:bottom, 15:335] > cut, rock, cut, 10)
                        )
            else:
                for i, f in enumerate(seq):
                    left, right = [
                        40 + np.argmax(f[40:101, x : x + 12].mean(axis=1)) for x in (150, 220)
                    ]
                    split.append([start + i / 10, left, right, left - right])
    table(
        rows,
        "boots_motion.csv",
        "action feature threshold frames reference_span corrected_span90",
        check,
    )
    table(split, "uncouple.csv", "movie_s left_y right_y difference", check)


def instrument(archive, check):
    sys.path.insert(0, str(archive))
    with (archive / "path" / "ignitions.csv").open() as fp:
        source = next(r for r in csv.DictReader(fp) if r["site"] == "15")
    t, metrics = seismic(source)
    _, sp, _ = series(source)
    rails = np.any((sp == 0) | (sp == 1023), axis=1)
    metrics["trim"] = np.where(rails, np.nan, metrics["SP"])
    cases = [
        [label, code, start, ORIGIN + base + start]
        for code, (base, scenes) in MOVIES.items()
        for start, label in scenes.items()
    ]
    starts = np.array([c[-1] for c in cases])
    rows = []
    for width in (5, 3, 7):
        for shift in range(-3, 4):
            times = starts + shift + (5 - width) // 2
            scores = [scan(t, v, times, width, 0.8)[0] for v in metrics.values()]
            for i, (label, code, start, _) in enumerate(cases):
                row = [round(values[i], 3) if np.isfinite(values[i]) else "" for values in scores]
                rows.append([label, code, start, width, shift, stamp(times[i]), *row])
    table(rows, "boots.csv", "action clip movie_s width shift_s start_utc sp lp sp_no_limits", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    visuals(args.cache, args.check)
    instrument(args.archive.resolve(), args.check)
