"""Recompute the control counts and compare both orbits to the CFHT centroids offline."""

import csv
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np

from orbit import inputs

ROOT = Path(__file__).resolve().parent


def read(name, field=None):
    with (ROOT / f"{name}.csv").open() as stream:
        return [r for r in csv.DictReader(stream) if field is None or r["field"] == field]


def screen(field, count, strong, comparisons, before):
    candidate, *controls = read("controls", field)
    assert candidate["east"] == candidate["north"] == "0"
    registrations = read("registration", field)
    assert len(registrations) == count + 3
    for r in registrations:
        assert int(r["stars"]) >= 6 and float(r["median_error_as"]) <= 0.35
        assert float(r["edge_px"]) >= 20
    scores = [float(r["score"]) for r in read("scores", field)]
    assert len(scores) == count and sum(s >= 4 for s in scores) == strong
    cutoff = float(candidate["median"])
    assert abs(median(scores) - cutoff) <= 0.001
    assert cutoff >= 5 and strong >= 3 and float(candidate["static"]) < 4
    assert len(controls) == comparisons
    high = [c for c in controls if float(c["median"]) >= cutoff and int(c["persistent"]) >= 3]
    assert len(high) == before and not any(float(c["static"]) < 4 for c in high)
    print(field, "median", cutoff, "persistent", strong, "controls", len(high), "of", comparisons,
          "before reference veto and zero after")


def forecast():
    orbit, rows, seed, _ = inputs("C024")
    measured = [("T09", float(r["mjd_utc"]), float(r["ra_deg"]), float(r["dec_deg"]), np.nan)
                for r in read("centroids")]
    test, _ = orbit.model(rows + measured, planets=True)
    for n, distances in [(9, [78.375, 54.760]), (12, [0.377, 0.105])]:
        residual, sigma = orbit.model(rows[:n], planets=True)
        solution = orbit.fit(residual, sigma, np.ones(n, dtype=bool), seed)
        errors = test(solution.x)[len(rows):]
        axes = orbit.axes(test, solution, slice(len(rows), None))
        radial = [np.linalg.norm(np.mean(night, axis=0)) for night in (errors[:6], errors[6:])]
        print(n, "inputs, mean offsets", np.round(radial, 3), "major axes", np.round(axes[[0, 6], 1], 3))
        np.testing.assert_allclose(radial, distances, atol=0.02 if n == 9 else 0.001)


if __name__ == "__main__":
    assert sha256((ROOT / "predictions.csv").read_bytes()).hexdigest() == (
        "e8b30f098ee78821626261da6418e74af215196b8a407e1617676c53d5842209")
    assert sha256((ROOT / "protocol.md").read_bytes()).hexdigest() == (
        "6efb23bc12c053cd43001338d9aeb885d841aca160aae69c77ab1fdf971e3896")
    screen("2014-07-27", 6, 5, 199, 21)
    screen("2016-02-02", 7, 7, 230, 7)
    forecast()
