"""Constrain the October ranking to UTC blocks at equal monthly cost."""

import argparse
import csv
from pathlib import Path

import numpy as np

from audit_pooled import HOURS, QUOTA, W, evaluate, hash_of, references, scores


def selections(values):
    indexes = np.arange(HOURS * 720).reshape(HOURS, 720)[:, 12:].ravel()
    permutation = np.random.default_rng(20261216).permutation(len(indexes))
    ordered = indexes[np.argsort(permutation)]
    for name, v in values.items():
        rank = np.empty(len(v), np.int64)
        rank[ordered[np.argsort(-v[ordered], kind="stable")]] = np.arange(len(ordered))
        for hours in (1, 2, 3, 4, 6, 8, 12, 24, 48, 72, 168, 744):
            chosen = {pct: np.zeros(len(v), bool) for pct in QUOTA}
            for start in range(0, HOURS, hours):
                block = indexes[start * W : (start + hours) * W]
                assert len(block) % W == 0
                ids = block[np.argsort(rank[block])]
                for pct, n in QUOTA.items():
                    chosen[pct][ids[: len(block) // W * n]] = True
            for pct, mask in chosen.items():
                assert mask.sum() == HOURS * QUOTA[pct]
                yield name, hours, pct, mask


def run(args):
    selection = list(selections(scores(args.index, args.predictions)))
    left, right = references(args.labels)
    with args.output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        for i, (name, hours, pct, mask) in enumerate(selection):
            metrics, expected = evaluate(left, right, mask)
            if not i:
                writer.writerow(
                    [
                        "method",
                        "hours",
                        "budget",
                        *metrics,
                        "conditional_random",
                        "slots_on_marked_dates",
                        "sha256",
                    ]
                )
            counts = [v.sum() for v in metrics.values()]
            focus = metrics["selected"][metrics["marks"] > 0].sum()
            writer.writerow(
                [
                    name,
                    hours,
                    pct,
                    *counts,
                    f"{expected.sum():.9f}",
                    focus,
                    hash_of(mask),
                ]
            )
            if pct == 10 and hours in (1, 6, 24, 744):
                print(name, hours, metrics["any"].sum(), metrics["center"].sum(), focus)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("labels", type=Path)
    parser.add_argument("output", type=Path)
    run(parser.parse_args())
