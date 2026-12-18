# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["numpy==2.5.5"]
# ///
"""Fit a waveform contrast on the first attempt and apply it unchanged to the second."""

import argparse
import csv
from datetime import time

import numpy as np
from motion import HERE, TAPE_WORDS, frames, table
from pause import SP_WORDS
from pulls_check import series


def read(name):
    with (HERE / name).open() as fp:
        return list(csv.DictReader(fp))


def windows():
    for row in read("solo.csv"):
        if row["metric"] == "SP" and row["label"]:
            yield "solo", row["center_utc"], row["label"], 0
    for row in read("voice.csv"):
        yield "speech", row["utc"], "count" if int(row["counting"]) else "other", 0
    for row in read("boots.csv"):
        if row["width"] == "5":
            yield "film", row["start_utc"], row["action"], int(row["shift_s"])


def profiles(t, sp):
    x = sp.astype(float)
    rail = ((x == 0) | (x == 1023)).any(axis=1)
    delta = np.diff(x, axis=1)[:, np.diff(SP_WORDS) == 2]
    strength = np.sqrt(np.mean(delta**2, axis=1))
    x -= x.mean(axis=1, keepdims=True)
    words = np.array(SP_WORDS)
    lag = (words[None, :] - words[:, None]) // 2
    columns = []
    for k in range(1, 13):
        i, j = np.where(lag == k)
        a, b = x[:, i], x[:, j]
        length = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
        columns.append(
            np.divide((a * b).sum(axis=1), length, out=np.full(len(t), np.nan), where=length > 0)
        )
    return t, rail, np.column_stack([strength, *columns])


def records():
    t, fields, _, ok = frames(HERE.parents[1], unpack=True)
    use = ok & (t > 18 * 3600)
    first = profiles(t[use], fields[use][:, [TAPE_WORDS.index(i) for i in SP_WORDS]])
    source = next(row for row in read("../ignitions.csv") if row["site"] == "15")
    t, sp, _ = series(source)
    return first, profiles(t, sp)


def measure(record, group, utc, trim):
    clock = time.fromisoformat(utc)
    start = clock.hour * 3600 + clock.minute * 60 + clock.second - 5 * (group == "solo")
    width = 5 if group == "film" else 10
    t, rail, values = record
    lo, hi = np.searchsorted(t, [start, start + width])
    data = values[lo:hi]
    if trim:
        data = data[~rail[lo:hi]]
    if not len(data) or not np.isfinite(data).all():
        raise ValueError(f"Missing profile for {group} at {utc}")
    return len(data), len(data) * 32 / (width * 53), np.median(data, axis=0)


def replay(check):
    first, second = records()
    cases = list(windows())
    results, model = [], []
    for trim in (True, False):
        counts, fractions, values = zip(
            *[measure(first if g == "solo" else second, g, utc, trim) for g, utc, _, _ in cases]
        )
        values = np.array(values)
        shape = values[:, 1:]
        lifts = shape[[label == "lift" for _, _, label, _ in cases]]
        control = shape[[g == "solo" and label == "other" for g, _, label, _ in cases]].mean(axis=0)
        a, b = lifts - control
        weight = (a + b) / np.linalg.norm(a + b)
        for k, row in enumerate(zip(a, b, weight), 1):
            model.append([int(trim), k, *np.round(row, 8)])
        for case, n, frac, strength, score in zip(
            cases, counts, fractions, values[:, 0], shape @ weight, strict=True
        ):
            results.append(
                [
                    int(trim),
                    *case,
                    n,
                    round(frac, 4),
                    int(frac < 0.6),
                    round(strength, 4),
                    round(score, 7),
                ]
            )
    table(model, "weights.csv", "trim lag first second weight", check)
    table(results, "shape.csv", "trim group utc action shift frames coverage low sp score", check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    replay(parser.parse_args().check)
