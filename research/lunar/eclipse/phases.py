"""Slide the probe time through each minute with both frozen pair readers."""

import argparse
import json

import numpy as np

from prepare import RATE
from learn import HERE, aggregate, inputs, station_scores
from rank import save


def trials():
    specs = json.loads((HERE / "rules.json").read_text())
    data = list(inputs("test"))
    last = np.cumsum([len(sites) for _, _, sites in data])
    groups = list(zip([0, *last[:-1]], last, strict=True))
    for phase in range(60):
        start = phase * RATE
        samples = np.stack(
            [
                x.reshape(720, -1)[:, start : start + 52]
                for _, _, sites in data
                for x in sites.values()
            ]
        )
        for name, lag in (("search", 51), ("adjacent", 1)):
            rule = specs[name]
            scores = station_scores(abs(samples[:, :, 0] - samples[:, :, lag]), rule)
            by_date = [
                (i, f"{aggregate(scores[a:b], rule['pool']):.8f}")
                for i, (a, b) in enumerate(groups)
                if b - a >= 2
            ]
            order = sorted(by_date, key=lambda pair: (-float(pair[1]), pair[0]))
            for rank, (i, value) in enumerate(order, 1):
                day, kind, _ = data[i]
                yield name, phase, day, kind, value, rank


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    save("phases", ("method", "second", "day", "kind", "score", "rank"), trials(), args.check)
