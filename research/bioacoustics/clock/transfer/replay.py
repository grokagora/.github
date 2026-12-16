"""Audit agreement by exact products with explicit circular mask matrices."""

import argparse
import csv
from collections import Counter
from pathlib import Path

import numpy as np

SEEDS = (20261219, 20261220, 20261221)
LAYOUT = {"short": (240, 168, 92), "hours": (2241, 708, 261)}


def winners(ranks, rotations, marked, reference, target):
    if not len(marked) or not len(reference):
        return None, None
    n = ranks.shape[1]
    weight = np.zeros(n)
    weight[marked] = len(reference)
    weight[reference] = -len(marked)
    # The worst-case sum of absolute products is below 2^30. All products and sums are exact in binary64.
    scores = ranks.dot(weight[rotations])
    maxima = scores.max(axis=1)
    if not np.isfinite(maxima).all():
        raise ArithmeticError("Nonfinite matrix product")

    def unique():
        tied = np.flatnonzero(maxima == maxima.max())
        if len(tied) == 1:
            i = int(tied[0])
            shifts = np.flatnonzero(scores[i] == maxima[i])
            if len(shifts) == 1:
                return i, int(shifts[0])
        return None

    present = unique()
    maxima[target] = -np.inf
    return present, unique()


def agree(proposals):
    return tuple(
        a[0] if len(set(a)) == 1 else None for a in zip(*proposals, strict=True)
    )


def audit(path):
    name = path.stem
    n, t, q = LAYOUT[name]
    with np.load(path, allow_pickle=False) as data:
        ranks = data["ranks"].astype(float)
        masks = data["masks"]
        answers = data["answers"]
    if ranks.shape != (n, t) or masks.shape != (q, t) or answers.shape != (q, 2):
        raise ValueError("Unexpected corpus")
    if np.any(ranks.sum(axis=1) != t * t) or not (
        ranks.min() >= 1 and ranks.max() < 2 * t
    ):
        raise ValueError("Invalid ranks")
    rotations = np.subtract.outer(np.arange(t), np.arange(t)) % t
    streams = [np.random.default_rng(s) for s in SEEDS]
    for i, mask in enumerate(masks):
        group = (
            "array"
            if name == "short"
            else "antarctic"
            if i < 81
            else "pacific"
            if i < 100
            else "week"
        )
        target, offset = map(int, answers[i])
        pos = np.flatnonzero(mask)
        neg = np.array(
            [j for j in range(t) if not (mask[j - 1] or mask[j] or mask[(j + 1) % t])],
            dtype=int,
        )
        votes = []
        results = {"whole": winners(ranks, rotations, pos, neg, target)}
        for seed, stream in zip(SEEDS, streams, strict=True):
            left = stream.permutation(pos)
            right = stream.permutation(neg)
            halves = [
                winners(ranks, rotations, left[k::2], right[k::2], target)
                for k in (0, 1)
            ]
            votes.extend(halves)
            results[str(seed)] = agree(halves)
        results["strict"] = agree(votes)
        for label, (present, missing) in results.items():
            yield (
                group,
                i,
                len(pos),
                target,
                offset,
                label,
                *((present or (-1, -1)) + (missing or (-1, -1))),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(
            [
                "archive",
                "query",
                "marked",
                "target",
                "offset",
                "rule",
                "present",
                "shift",
                "missing",
                "withheld_shift",
            ]
        )
        for name in ("hours",):
            rows = list(audit(args.data / (name + ".npz")))
            writer.writerows(rows)
            out.flush()
            counts = Counter()
            for group, i, size, target, offset, label, p, ps, m, ms in rows:
                for source in [group, "combined"] if name == "hours" else [group]:
                    for k in [0, 20] if size >= 20 else [0]:
                        code = 0 if (p, ps) == (target, offset) else 1 if p != -1 else 2
                        counts[source, k, label, code] += 1
                        counts[source, k, label, 3 if m != -1 else 4] += 1
            for source, k, label in sorted({s[:3] for s in counts}):
                print(
                    source,
                    k,
                    label,
                    *(counts[source, k, label, key] for key in range(5)),
                    flush=True,
                )


if __name__ == "__main__":
    main()
