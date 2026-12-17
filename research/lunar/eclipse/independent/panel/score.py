# /// script
# requires-python = ">=3.12,<3.13"
# dependencies = ["spiceypy==8.4.0", "numpy==2.5.5", "scipy==1.18.1"]
# ///
"""Score the fixed tests. Positive residuals mean later observations."""

import csv
from collections import defaultdict
from datetime import datetime
from statistics import median

import numpy as np

from edges import HERE, crossings, traces
from folding import estimate
from fresh import BIAS, cases


def timestamp(d, utc):
    return (datetime.fromisoformat(utc[:-1]) - datetime.fromisoformat(d)).total_seconds()


def get_edges(curves):
    times = {}
    for channel, (t, x) in curves.items():
        try:
            times[channel] = crossings(t, x)
        except ValueError as exc:
            if str(exc) not in ("No crossing", "Missing edge"):
                raise
            print(channel, exc)
    return times


def score():
    data = defaultdict(dict)
    for (d, s, c), trace in traces([HERE / "partial.csv.gz"]):
        data[d, s][c] = trace
    with (HERE / "predictions.csv").open() as fp:
        predictions = {(r["date"], r["site"]): r for r in csv.DictReader(fp)}
    yield ["date", "site", "channels", "observed_s", "center_error_s", "entrance_error_s",
           "reference_error_s", "quadratic_error_s", "mirror_error_s", "relaxed_error_s",
           "AX4_minus_AX6_out_s", "AX5_minus_AX6_out_s"]
    for d, s, moon in cases():
        print(d, s, flush=True)
        forecast = predictions[d, s]
        curves = data[d, s]
        times = get_edges(curves)
        observation = [""] * 4
        if forecast["half_in_utc"] and len(times) == (1 if s == "12" else 3):
            t = median(pair[0] for pair in times.values())
            ref = timestamp(d, forecast["half_in_utc"]) + BIAS
            observation = [round(t, 2)] + [
                round(t - float(forecast[k]), 2) if forecast[k] else ""
                for k in ("center_pred_s", "entrance_pred_s")
            ] + [round(t - ref, 2)]
        origin = (moon - datetime.fromisoformat(d)).total_seconds() - 21600
        expected = timestamp(d, forecast["peak_utc"])
        candidates = estimate(list(curves.values()), origin)
        errors = ["" if t is None else round(t - expected - correction, 2)
                  for t, correction in zip(candidates, (20.1, 92.2, 92.2), strict=True)]
        pairs = [round(times[ch][1] - times["AX6"][1], 2) if ch in times and "AX6" in times else ""
                 for ch in ("AX4", "AX5")]
        yield [d, s, len(curves), *observation, *errors, *pairs]


if __name__ == "__main__":
    table = list(score())
    with (HERE / "scores.csv").open("w") as fp:
        csv.writer(fp, lineterminator="\n").writerows(table)
    for i in range(4, 10):
        errors = [abs(row[i]) for row in table[1:] if row[i] != ""]
        if errors:
            print(table[0][i], len(errors), "mean abs / max", np.mean(errors), max(errors))
