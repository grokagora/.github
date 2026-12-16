"""Reallocate exactly 71 reviews per retained hour in aggregate after excluding each date."""

import argparse
import csv
from pathlib import Path

import numpy as np

from audit_pooled import HOUR, HOURS, W, evaluate, hash_of, references, scores


def orders(values):
    indexes = np.arange(HOURS * 720).reshape(HOURS, 720)[:, 12:].ravel()
    tie = np.random.default_rng(20261216).permutation(len(indexes))
    ordered = indexes[np.argsort(tie)]
    for name, v in values.items():
        rank = ordered[np.argsort(-v[ordered], kind="stable")]
        by_hour = rank[np.argsort(rank // 720, kind="stable")].reshape(HOURS, W)
        assert np.all(by_hour // 720 == np.arange(HOURS)[:, None])
        yield name, rank, by_hour


def choices(values):
    ranks = list(orders(values))
    hours = np.arange(HOURS)
    for day in range(31):
        retain = hours // 24 != day
        local = {}
        budgets = {"file": retain.astype(int) * 71}
        for name, order, by_hour in ranks:
            keep = order[retain[order // 720]][:51120]
            budgets[name] = np.bincount(keep // 720, minlength=HOURS)
            local[name] = by_hour
        for allocation, quota in budgets.items():
            for method, within in local.items():
                if allocation not in ("file", method, "context"):
                    continue
                mask = np.zeros(HOURS * 720, bool)
                mask[within[np.arange(W) < quota[:, None]]] = True
                assert (
                    mask.sum() == 51120 and not mask.reshape(HOURS, 720)[~retain].any()
                )
                yield day, allocation, method, mask


def run(args):
    chosen = choices(scores(args.index, args.predictions))
    left, right = references(args.labels)
    with args.output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        for i, (day, allocation, method, mask) in enumerate(chosen):
            other = left // (24 * HOUR) != day
            metrics, expected = evaluate(left[other], right[other], mask)
            if not i:
                writer.writerow(
                    [
                        "omitted_date",
                        "omitted_marks",
                        "allocation",
                        "ranking",
                        *metrics,
                        "fraction",
                        "conditional_random",
                        "sha256",
                    ]
                )
            fraction = metrics["any"].sum() / other.sum()
            writer.writerow(
                [
                    f"2022-10-{day + 1:02}",
                    (~other).sum(),
                    allocation,
                    method,
                    *(v.sum() for v in metrics.values()),
                    f"{fraction:.9f}",
                    f"{expected.sum():.9f}",
                    hash_of(mask),
                ]
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("labels", type=Path)
    parser.add_argument("output", type=Path)
    run(parser.parse_args())
