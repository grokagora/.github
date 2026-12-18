"""Which reconstructed component responded to the July 31 offset commands?"""

import argparse
import csv
from datetime import datetime
from pathlib import Path

import numpy as np

import field

HERE = Path(__file__).resolve().parent


def selected_times(code):
    midnight = datetime(1971, 7, 31)
    with (HERE / "ranges.csv").open() as fp:
        return [
            (row["utc"], (datetime.fromisoformat(row["utc"]) - midnight).total_seconds())
            for row in csv.DictReader(fp)
            if row["accepted_octal"] == code and row["utc"].startswith("1971-07-31")
        ]


def jul31(cache):
    return np.array([(t, *v) for t, v in field.vectors(cache, day_offset=-1) if v and 72000 < t < 86400])


def main(cache):
    basis = np.loadtxt(HERE / "basis.csv", delimiter=",", skiprows=1, usecols=(2, 3, 4))
    for label, (up, east, north) in zip("ABC", basis, strict=True):
        azimuth = np.degrees(np.arctan2(east, north)) % 360
        elevation = np.degrees(np.arctan2(up, np.hypot(north, east)))
        print(label, f"azimuth {azimuth:.2f}°, elevation {elevation:.2f}°")
    records = jul31(cache)
    times = records[:, 0]
    projected = np.linalg.solve(basis.T, records[:, 1:].T).T
    for utc, target in selected_times("124"):
        mask = np.abs(times - target) <= 10
        t = times[mask]
        steps = np.diff(projected[mask], axis=0)
        if not (np.all(np.diff(t) < 0.31) and len(steps) >= 60):
            raise ValueError(f"Gap around {utc}")
        peak = np.max(np.abs(steps), axis=0)
        times_b = (t[1:] - target)[np.abs(steps[:, 1]) > 32]
        print(utc, *(round(x, 2) for x in peak), "B jumps at", times_b.round(3))

    (flip,) = selected_times("131")
    elapsed = times - flip[1]
    for event in (160, 170, 180):
        mask = (elapsed >= event - 5) & (elapsed < event + 5)
        t = elapsed[mask]
        steps = np.diff(projected[mask], axis=0)
        i = np.argmax(np.where(np.diff(t) < 0.31, np.linalg.norm(steps, axis=1), -1))
        print("Flip", event, "largest change at", round(t[i + 1], 3), steps[i].round(2))
        for j in np.flatnonzero(np.diff(t) > 0.31):
            print("Gap", t[j : j + 2].round(3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=HERE / ".raw")
    main(parser.parse_args().cache)
