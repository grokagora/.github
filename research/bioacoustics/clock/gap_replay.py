"""Search all recordings and circular alignments using only energy ranks and binary patterns."""

import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy import fft

BINS = 708
BASE = Path(__file__).resolve().parent


def inputs(root):
    ranks = np.fromfile(root / "ranks.bin", dtype="<u2").reshape(1113, BINS)
    patterns = np.array(
        [list(row) for row in (root / "patterns.txt").read_text().splitlines()],
        dtype="u1",
    )
    if (
        patterns.shape != (81, BINS)
        or patterns.max() > 1
        or not patterns.any(axis=1).all()
    ):
        raise ValueError("Invalid patterns")
    if (
        not (ranks.sum(1) == BINS**2).all()
        or ranks.min() < 1
        or ranks.max() >= 2 * BINS
    ):
        raise ValueError("Invalid ranks")
    return fft.rfft(ranks.astype(float)), patterns.astype(bool)


def search(spectrum, pattern):
    ref = ~(pattern | np.roll(pattern, 1) | np.roll(pattern, -1))
    w = pattern.astype(np.int32) * ref.sum() - ref.astype(np.int32) * pattern.sum()
    result = fft.irfft(spectrum * fft.rfft(w.astype(float)).conj(), n=BINS)
    rounded = np.rint(result)
    if np.max(abs(result - rounded)) > 0.001:
        raise ArithmeticError("Correlation failed its integer check")
    return rounded.astype(np.int32)


def shuffle(pattern, rng):
    positions = np.flatnonzero(pattern)
    gaps = np.diff(np.r_[positions, positions[0] + BINS])
    seq = rng.permutation(gaps)
    randomized = np.zeros(BINS, dtype=bool)
    randomized[(positions[0] + np.r_[0, np.cumsum(seq[:-1])]) % BINS] = True
    return randomized, np.array_equal(gaps, seq)


def credit(scores, truth):
    best = scores.max()
    return float(scores[truth] == best) / np.count_nonzero(scores == best)


def grade(root, draws):
    spectrum, patterns = inputs(root)
    answers = np.loadtxt(root / "answers.csv", delimiter=",", skiprows=1, dtype=int)
    rngs = [np.random.default_rng(20261218 + j) for j in draws]
    for i, pattern in enumerate(patterns):
        for draw, rng in zip(draws, rngs, strict=True):
            query, unchanged = (pattern, False) if draw < 0 else shuffle(pattern, rng)
            scores = search(spectrum, query)
            winner, shift = np.unravel_index(scores.argmax(), scores.shape)
            source, alignment = answers[i]
            exact = credit(scores, (source, alignment)) if draw < 0 else ""
            yield [
                draw,
                i,
                int(pattern.sum()),
                winner,
                shift,
                exact,
                credit(scores.max(axis=1), source),
                int(unchanged),
            ]


def batch(args):
    return list(grade(*args))


def run(args):
    if not 0 <= args.draws <= 100 or not 1 <= args.workers <= 8:
        raise ValueError("Use 0–100 permutations and 1–8 workers")
    original = list(grade(args.data, [-1]))
    print(
        "Joint credit",
        sum(r[5] for r in original),
        "hour credit",
        sum(r[6] for r in original),
        flush=True,
    )
    records = original
    if args.draws:
        with ProcessPoolExecutor(args.workers) as pool:
            groups = [
                (args.data, range(start, min(start + 4, args.draws)))
                for start in range(0, args.draws, 4)
            ]
            for values in pool.map(batch, groups):
                records.extend(values)
                print("Completed", values[-1][0] + 1, "permutations", flush=True)
    with args.output.open("w") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(
            ["draw", "query", "marks", "winner", "offset", "exact", "hour", "unchanged"]
        )
        writer.writerows(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=BASE)
    parser.add_argument("--output", type=Path, default=Path("replay.csv"))
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--draws", type=int, default=0)
    run(parser.parse_args())
