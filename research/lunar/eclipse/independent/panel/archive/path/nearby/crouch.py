# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Compare four TV movements and two rests with the August 1 solo pull windows."""

import argparse
import subprocess
from pathlib import Path

import numpy as np
import sight
from match import changes, compatible, scores
from motion import HERE, LP_WORDS, TAPE_WORDS, frames, stamp, table
from pause import SP_WORDS, scan
from solo import LIFTS, ZERO

MOVIES = {
    1473326: "f7fb521c8ffc971fc3033e1fd717197560c193e5044549a73842588472b2c27e",
    1473840: "4f69dc09746141e571ee553d840020444352eaf5e22b69e5b171ae63a6389d47",
    1475315: "f78ffeae13dcf39cc80fed0d35b932c74484376145ff703435c5826831c58aea",
    1482604: "dbad6e1b67018a665f1592e94e3fcc91613adc82cf7159e91e88ecc7fafd1237",
}
# The ground speaker follows the opening tone. These cues check the clip timebase.
TONES = {1473326: 6.0, 1473840: 119.85, 1475315: 112.9, 1482604: 57.75}

# Clip ID, first and last second (exclusive), fixed reference, suit x range.
SCENES = [
    (1473326, 3, 26, (68, 73, 55, 43), 136, 250),
    (1473840, 135, 152, (72, 70, 55, 45), 175, 300),
    (1475315, 117, 129, (196, 31, 76, 114), 27, 174),
    (1482604, 70, 76, (257, 153, 64, 69), 135, 258),
]
CENTERS = {
    "hop": 17 * 3600 + 7 * 60 + 26,
    "rest_1": 17 * 3600 + 7 * 60 + 41,
    "turn": 17 * 3600 + 14 * 60 + 50,
    "rest_2": 17 * 3600 + 14 * 60 + 58,
    "step_back": 17 * 3600 + 29 * 60 + 16,
    "pickup": 18 * 3600 + 75,
    "pull_1": ZERO + LIFTS[0],
    "pull_2": ZERO + LIFTS[1],
}


def check_tone(movie, second):
    data = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            movie,
            "-vn",
            "-ar",
            "12000",
            "-ac",
            "1",
            "-f",
            "s16le",
            "-",
        ]
    )
    i = round(second * 12000)
    samples = np.frombuffer(data, "<i2")[i - 12000 : i + 12000]
    fft = np.abs(np.fft.rfft(samples.reshape(-1, 600), axis=1))
    band = fft[:, 126:128].max(axis=1)
    loud = np.flatnonzero(band > 0.3 * band.max())
    if len(loud) < 3 or abs(loud[0] - 20) > 2:
        raise ValueError(f"Check audio cue at {second} in {movie.name}")


def review(cache, check):
    cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for code, first, last, box, left, right in SCENES:
        name = f"a15v.{code}.mpg"
        sight.CLIPS[name] = MOVIES[code]
        movie = sight.video(cache, name, False)
        check_tone(movie, TONES[code])
        series = sight.frames(movie, first, last)
        for i, im in enumerate(series[::2]):
            dx, dy, ncc = sight.match(series[0], im, box, 8, 8)
            y, x = np.where(im[:77, left:right] > 150)
            top = np.percentile(y, 4) - dy
            center = np.median(x) + left - dx
            stem = ["", "", ""]
            if code == 1482604:
                # The glove clears the stem as the commander crouches.
                sx, sy, corr = sight.match(series[26], im, (245, 86, 14, 32), 6, 8)
                stem = [sx - dx, sy - dy, corr]
            rows.append(
                [code, round(first + i / 5, 1), dx, dy, ncc, round(center, 1), round(top, 1), *stem]
            )
    table(
        rows,
        "crouch_tv.csv",
        "clip seconds dx dy ncc suit_x upper_y stem_dx stem_dy stem_ncc",
        check,
    )


def replay(archive, check):
    t, fields, _, good = frames(archive, unpack=True)
    use = good & (t > min(CENTERS.values()) - 15) & (t < max(CENTERS.values()) + 15)
    t = t[use]
    sp = fields[use][:, [TAPE_WORDS.index(i) for i in SP_WORDS]]
    lp = fields[use][:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    rms, rail = changes(sp, lp)
    sp_only = rms[:, 0].copy()
    sp_only[((sp == 0) | (sp == 1023)).any(axis=1)] = np.nan
    rms[rail] = np.nan
    rows = []
    for width in (10, 5):
        for offset in (0, -3, 3):
            starts = np.array(list(CENTERS.values())) - width / 2 + offset
            channels = [scan(t, v, starts, width, 0.8) for v in rms.T]
            values = np.array([v for v, _ in channels]).T
            single, n = scan(t, sp_only, starts, width, 0.8)
            if width == 10:
                np.testing.assert_allclose(values, scores(starts, t, sp, lp))
            matches = [compatible(target, values, 1.25) for target in values[-2:]]
            for j, (name, center) in enumerate(CENTERS.items()):
                a, b = np.searchsorted(t, [starts[j], starts[j] + width])
                entry = [round(v, 5) if np.isfinite(v) else "" for v in values[j]]
                compare = [int(m[j]) for m in matches] if np.isfinite(values[j]).all() else ["", ""]
                valid = sp_only[a:b][np.isfinite(sp_only[a:b])]
                summary = (
                    [round(single[j], 5), round(valid.max(), 5)] if np.isfinite(single[j]) else ["", ""]
                )
                rows.append(
                    [
                        name,
                        stamp(center),
                        width,
                        offset,
                        int(channels[0][1][j]),
                        int(rail[a:b].sum()),
                        *entry,
                        *compare,
                        int(n[j]),
                        *summary,
                    ]
                )
    table(
        rows,
        "crouch.csv",
        "scene utc width shift frames rails sp x y z match_1 match_2 sp_frames sp_only sp_max",
        check,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    args = parser.parse_args()
    review(args.cache, args.check)
    replay(args.archive, args.check)
