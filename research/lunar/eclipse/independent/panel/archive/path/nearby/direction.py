"""Check whether solo and joint pulls have similar horizontal polarization."""

import argparse
import csv
from datetime import datetime

import numpy as np
from motion import HERE, LP_WORDS, TAPE_WORDS, frames, stamp, table
from pulls_check import series
from solo import LIFTS, ZERO


def shape(t, lp, start, duration):
    section = lp[(t >= start) & (t < start + duration), :, :2]
    ok = ((section > 0) & (section < 1023)).all(axis=(1, 2))
    if ok.sum() < duration * 53 / 32 * 0.8:
        raise ValueError(f"Check coverage at {start}")
    d = np.diff(section[ok], axis=1).reshape(-1, 2).astype(float)
    g = d.T @ d
    return g / np.trace(g), int(ok.sum())


def describe(matrix):
    w, v = np.linalg.eigh(matrix)
    a = np.degrees(np.arctan2(v[1, 1], v[0, 1])) % 180
    return [*np.round([matrix[0, 0], matrix[0, 1], matrix[1, 1]], 7), round(w[1] - w[0], 6), round(a, 4)]


def replay(check):
    archive = HERE.parents[1]
    t, fields, _, ok = frames(archive, unpack=True)
    solo = fields[ok][:, [TAPE_WORDS.index(i) for i in LP_WORDS]].reshape(-1, 4, 3)
    with (HERE.parent / "ignitions.csv").open() as fp:
        tape = next(row for row in csv.DictReader(fp) if row["site"] == "15")
    t2, _, joint = series(tape)
    with (HERE / "voice.csv").open() as fp:
        calls = list(csv.DictReader(fp))
    out, scores = [], []
    for duration in [10, 5]:
        matrices = []
        for center in ZERO + LIFTS:
            m, n = shape(t[ok], solo, center - duration / 2, duration)
            matrices.append(m)
            out.append([duration, 1, stamp(center), "lift", n, *describe(m), ""])
        template = np.mean(matrices, axis=0)
        a, b = [describe(m)[-1] for m in matrices]
        difference = min(abs(a - b), 180 - abs(a - b))
        group = {0: [], 1: []}
        for row in calls:
            d = datetime.fromisoformat("1971-08-02T" + row["utc"])
            start = (d - datetime(1971, 8, 2)).total_seconds()
            m, n = shape(t2, joint, start, duration)
            distance = np.linalg.norm(m - template)
            label = int(row["counting"])
            group[label].append(distance)
            out.append(
                [
                    duration,
                    2,
                    row["utc"],
                    "count" if label else "other",
                    n,
                    *describe(m),
                    round(distance, 7),
                ]
            )
        x, y = np.array(group[1]), np.array(group[0])
        wins = np.mean((x[:, None] < y) + 0.5 * (x[:, None] == y))
        scores.append(
            [
                duration,
                round(difference, 4),
                *np.round([np.median(x), np.median(y), wins], 6),
                int(difference < 30 and wins >= 2 / 3),
            ]
        )
    table(
        out, "direction.csv", "seconds august utc kind frames xx xy yy anisotropy angle distance", check
    )
    table(
        scores, "direction_scores.csv", "seconds solo_deg median_count median_other closer pass", check
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
