"""Out-of-time daily Poisson scores for Apollo deep moonquake nests."""

import argparse
import csv
import hashlib
import io
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DIGEST = "3c70c40c2b4dc03078102c33c2bfa4e536d5a3917b1ad1e5f83d13cd9a9046db"
START = date(1970, 1, 1)
CUT = (date(1975, 1, 1) - START).days
N = (date(1977, 10, 1) - START).days
MODELS = [
    ("two_months", 2, False, False, 0),
    ("long_period", 2, True, False, 0),
    ("third_harmonic", 3, True, False, 0),
    ("regularized", 2, True, False, 3),
    ("mixed", 2, True, True, 3),
    ("strict", 2, True, True, 3),
]


def catalogue(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected events.csv digest")
    records = []
    for row in csv.DictReader(io.StringIO(raw.decode())):
        if row["updated"] != "A" or int(row["cluster"]) <= 0:
            continue
        year, day, _ = map(int, row["event"].split("-"))
        day = (date(year, 1, 1) - START).days + day - 1
        if 0 <= day < N:
            records.append((day, int(row["cluster"])))
    day, nest = np.array(records).T
    counts = np.zeros((N, 1 + max(nest)))
    np.add.at(counts, (day, nest), 1)
    return counts


def design(order, long_period, mixed):
    a, b, c = 2 * np.pi / np.array([27.55455, 27.21222, 205.8918])
    freq = [j * w for w in (a, b) for j in range(1, order + 1)]
    if long_period:
        freq.append(c)
    if mixed:
        freq.extend(i * a + j * b for i in (1, 2) for j in (-2, -1, 1, 2))
    phase = np.outer(np.arange(N), freq)
    return np.column_stack((np.ones(N), np.sin(phase), np.cos(phase)))


def log_score(x, y, ridge, trim):
    train = x[trim : CUT - trim]
    obs = y[trim : CUT - trim]
    beta = np.zeros(x.shape[1])
    beta[0] = np.log(obs.mean())
    penalty = np.eye(len(beta)) * ridge
    penalty[0, 0] = 0

    def loss(b):
        eta = train @ b
        return np.exp(eta).sum() - obs @ eta + 0.5 * b @ penalty @ b

    for _ in range(60):
        mu = np.exp(train @ beta)
        grad = train.T @ (obs - mu) - penalty @ beta
        hessian = train.T @ (train * mu[:, None]) + penalty
        delta = np.linalg.solve(hessian, grad)
        if np.linalg.norm(delta) < 1e-8:
            break
        previous = loss(beta)
        while loss(beta + delta) > previous + 1e-9:
            delta *= 0.5
        beta += delta
    else:
        raise ValueError("Poisson regression failed to converge")
    test = slice(CUT + trim, N - trim)
    eta = x[test] @ beta
    # The omitted log-factorial cancels in every score difference.
    return y[test] @ eta - np.exp(eta).sum()


def compare(counts, model, order, long_period, mixed, ridge):
    strict = model == "strict"
    limit = CUT if strict else N
    trim = 2 if strict else 0
    ranks = np.argsort(-counts[:limit].sum(axis=0), kind="stable")[:15]
    x = design(order, long_period, mixed)
    totals = counts.sum(axis=1)
    for nest in ranks:
        target = counts[:, nest]
        other = totals - target
        past = np.r_[0, other[:-1]] + np.r_[0, 0, other[:-2]]
        future = np.r_[other[1:], 0] + np.r_[other[2:], 0, 0]
        base = log_score(x, target, ridge, trim)
        gains = [
            log_score(np.column_stack((x, feature)), target, ridge, trim) - base
            for feature in (past, future, other)
        ]
        yield [model, int(nest), base, *gains]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=Path, default=HERE.parents[5] / "events.csv")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    counts = catalogue(args.events)
    text = io.StringIO()
    out = csv.writer(text, lineterminator="\n")
    out.writerow(["model", "nest", "base", "past_gain", "future_gain", "same_day_gain"])
    print("model, all 15 or excluding A8 and A10, base, past gain, future gain, same-day gain")
    for spec in MODELS:
        rows = list(compare(counts, *spec))
        for model, nest, *scores in rows:
            out.writerow([model, nest, *[f"{v:.5f}" for v in scores]])
        for excluded in [(), (8, 10)]:
            sums = np.sum([row[2:] for row in rows if row[1] not in excluded], axis=0)
            print(spec[0], 15 - len(excluded), *[f"{v:.2f}" for v in sums])
    file = HERE / "scores.csv"
    if args.check:
        if file.read_bytes() != text.getvalue().encode():
            raise ValueError("scores.csv differs")
    else:
        file.write_bytes(text.getvalue().encode())


if __name__ == "__main__":
    main()
