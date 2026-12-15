"""Audit the complete witness sets, including the expensive Type I branch."""
import argparse
import csv
import hashlib
from collections import Counter
from math import isqrt
from pathlib import Path
from struct import Struct

from batch import large_d, primes, small_d, solve, type_i, type_ii

HERE = Path(__file__).resolve().parent
LIMITS = (1, 2, 3, 4, 8, 15, 16, 17, 31, 32, 63, 64, 65, 127, 256, 511, 1000, 4096, 10000)


def divisors(n):
    for e in range(1, isqrt(n) + 1):
        if n % e == 0:
            yield e
            if e*e != n:
                yield n // e


def direct_i(limit):
    for u in range(1, limit + 1):
        for d in range(1, limit // u + 1):
            m = 4*u*u*d + 1
            for e in range(1, isqrt(m) + 1, 2):
                if m % e == 0:
                    yield u, d, e, m // e


def direct_ii(limit):
    for u in range(1, limit + 1):
        for v in range(u, limit // u + 1):
            for e in divisors(u + v):
                yield u, v, e


def compare(limit, rows, expected):
    counts = Counter(rows)
    if counts.keys() != expected:
        raise ValueError(f"Witness mismatch at {limit}, example {next(iter(counts.keys() ^ expected))}")
    return counts.total()


def verify(limit):
    expected = set(direct_i(limit))
    visits = compare(limit, type_i(limit), expected)
    if limit <= 256:
        for split in (0, 1, isqrt(limit), limit):
            compare(limit, small_d(limit, split), {r for r in expected if r[1] <= split})
            compare(limit, large_d(limit, split), {r for r in expected if r[1] > split})
    second = set(direct_ii(limit))
    compare(limit, type_ii(limit), second)
    values = solve(limit)
    for n, solution in enumerate(values):
        if solution is None:
            continue
        x, y, z = solution
        if min(x, y, z) <= 0 or 4*x*y*z != n*(x*y + x*z + y*z):
            raise ValueError(f"Bad decomposition for {n}")
    missing = [p for p in primes(limit) if values[p] is None]
    if missing:
        raise ValueError(f"Missing primes at {limit}: {sorted(missing)}")
    digest = hashlib.sha256()
    row = Struct("<4Q")
    for item in sorted(expected):
        digest.update(row.pack(*item))
    return limit, len(expected), visits, len(second), len(list(primes(limit))), digest.hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = [verify(n) for n in LIMITS]
    path = HERE / "audit.csv"
    header = ("limit", "type_i_pairs", "visits", "type_ii_triples", "primes", "type_i_sha256")
    if args.check:
        with path.open(newline="") as stream:
            if list(csv.reader(stream)) != [list(map(str, r)) for r in [header, *rows]]:
                raise SystemExit("Audit changed")
    else:
        with path.open("w", newline="") as stream:
            csv.writer(stream, lineterminator="\n").writerows([header, *rows])
    print(f"Matched all {len(rows)} limits. Largest case", *rows[-1])
