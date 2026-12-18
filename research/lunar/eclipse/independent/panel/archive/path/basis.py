"""Reconstruct local integer changes from the three-dimensional magnetic record."""

import argparse
from pathlib import Path

import numpy as np

from continuity import save
from field import HERE, utc, vectors


def changes(v, a, b, count=1):
    part = v[(v[:, 0] >= a) & (v[:, 0] < b)]
    diff = part[count:] - part[:-count]
    ok = abs(diff[:, 0] - count * 0.30187) < 0.02
    return part[:-count, 0][ok], part[count:, 0][ok], diff[ok, 1:]


def fit(v):
    _, _, d = changes(v, 40200, 50400)
    length = np.linalg.norm(d, axis=1)
    d = d[(length >= 0.15) & (length <= 0.24)]
    d[d[:, 0] < 0] *= -1
    clusters = [d[abs(d[:, 2]) <= 0.06], d[d[:, 2] > 0.06], d[d[:, 2] < -0.06]]
    return np.array([group.mean(0) for group in clusters]), [len(g) for g in clusters]


def classify(d, basis):
    steps = d @ np.linalg.inv(basis)
    err = np.linalg.norm(d - np.rint(steps) @ basis, axis=1)
    return steps, err


def controls(v, basis):
    size = np.linalg.norm(basis, axis=1).mean()
    for label, a, b, k in [
        ("afternoon", 50400, 61200, 1),
        ("morning", 10800, 39600, 2),
        ("approach", 61711, 61773.831, 1),
    ]:
        _, _, d = changes(v, a, b)
        d = d[np.any(d != 0, axis=1)]
        for model, grid in [("learned", basis), ("cartesian", np.eye(3) * size)]:
            _, err = classify(d, grid * k)
            yield [
                label,
                model,
                k,
                len(d),
                int((err < 0.025).sum()),
                *np.round(np.quantile(err, [0.5, 0.95, 1]), 7),
            ]


def edges(v, basis):
    k = np.argmax(np.diff(v[:, 0]))
    start, end, d = changes(v, 40093.47, 61773.831, 7)
    values = np.linalg.norm(d, axis=1)
    steps, err = classify(d, basis)
    dominant = np.max(abs(steps), axis=1)
    for label, target, column in [("before", v[k, 0], end), ("after", v[k + 1, 0], start)]:
        (i,) = np.flatnonzero(column == target)
        s = steps[i]
        fraction = max(s**2) / (s @ s)
        _, _, short = changes(v, start[i], end[i] + 0.01)
        if len(short) != 7:
            raise ValueError(f"Bad timing at {target}")
        decoded, errors = classify(short, basis)
        rounded = np.rint(decoded).astype(int).sum(0)
        yield [
            label,
            utc(start[i]),
            utc(end[i]),
            *np.round(d[i], 3),
            round(values[i], 5),
            len(values),
            int((values > values[i]).sum()) + 1,
            int((dominant > dominant[i]).sum()) + 1,
            *np.round(s, 4),
            *rounded,
            round(fraction, 6),
            round(err[i], 6),
            round(errors.max(), 6),
        ]


def edge_steps(v, basis):
    k = np.argmax(np.diff(v[:, 0]))
    for label, first in [("before", k - 7), ("after", k + 1)]:
        section = v[first : first + 8]
        steps, err = classify(np.diff(section[:, 1:], axis=0), basis)
        for t, s, e in zip(section[1:, 0], steps, err):
            yield [label, utc(t), *np.rint(s).astype(int), round(e, 7)]


def main(args):
    v = np.array([[t, *r] for t, r in vectors(args.cache) if r is not None])
    basis, n = fit(v)
    groups = [[axis, total, *np.round(row, 9)] for axis, total, row in zip("ABC", n, basis)]
    save("basis", "direction n dx dy dz", groups, args.check)
    save("edge_steps", "edge end_utc a b c error_nt", list(edge_steps(v, basis)), args.check)
    checks = list(controls(v, basis))
    save(
        "precision",
        "sample method multiplier n within_limit median_nt p95_nt maximum_nt",
        checks,
        args.check,
    )
    if checks[0][4] < 0.95 * checks[0][3]:
        raise ValueError("Step reconstruction failed")
    save(
        "edges",
        "edge start_utc end_utc dx dy dz length_nt eligible rank max_component_rank a b c sum_a sum_b sum_c largest_fraction error_nt worst_step_nt",
        list(edges(v, basis)),
        args.check,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    p.add_argument("--cache", type=Path, default=HERE / ".raw")
    main(p.parse_args())
