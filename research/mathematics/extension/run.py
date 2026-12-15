"""Reproduce the global eight-prime sieve comparison, including the analytic tails."""

import argparse
import csv
import io
import subprocess
import tempfile
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import ceil, isqrt, prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
TABLE = HERE / "results.csv"
CUTOFF = 100000
PERIOD = 25878772920
SURVIVORS = 2101514
TARGET = Fraction(PERIOD, SURVIVORS)
COLUMNS = ("prefix", "limit", "square_classes", "tail_loss", "coarse", "partial", "weighted",
           "union", "full_q", "full_survivors", "second_q", "second_survivors")


def primes():
    sieve = bytearray([1]) * (CUTOFF + 1)
    for p in range(2, isqrt(CUTOFF) + 1):
        if sieve[p]:
            sieve[p * p::p] = bytes(CUTOFF // p - p + 1)
    return [p for p in range(2, CUTOFF + 1) if sieve[p]]


PRIMES = primes()


def squares(prefix):
    return prod((p - 1) // 2 for p in prefix)


def prefixes():
    pool = PRIMES[2:]
    first_six = pool[:6]
    for i, p in enumerate(pool):
        if 24 * prod(first_six) * p * p < TARGET * squares(first_six) * ((p - 1) // 2)**2:
            break
    if p != 73:
        raise ValueError("Unexpected seventh-prime cutoff")
    for prefix in combinations(pool[:i], 7):
        a = PERIOD * squares(prefix)
        b = a - 48 * prod(prefix) * SURVIVORS
        limit = CUTOFF if b <= 0 else a // b
        if b > 0 and limit >= CUTOFF:
            raise ValueError("Increase the finite search limit")
        if PRIMES[bisect_right(PRIMES, prefix[-1])] <= limit:
            yield prefix, limit


@cache
def divisors(n):
    ds = [1]
    for p in PRIMES:
        if n == 1:
            return ds
        if n % p == 0:
            n //= p
            ds += [p * d for d in ds]
    raise ValueError("Expected a squarefree divisor")


@cache
def multiplier(excluded, j, r):
    # The local maxima for (j,r)=(2,3) or (1,5) occur before exponent 10.
    product = Fraction(1)
    for p in PRIMES:
        if p >= (1 + j)**r:
            break
        if excluded % p:
            values = [Fraction((1 + j * a)**r, p**a) for a in range(11)]
            if values[-1] >= values[-2]:
                raise ValueError("Local maximum not bracketed")
            product *= max(values)
    return ceil(product)


def root(n, power):
    lo, hi = 0, 1
    while hi**power < n:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid**power >= n:
            hi = mid
        else:
            lo = mid
    return hi


def tail_loss(prefix):
    lost = 0
    for d in divisors(prod(prefix)):
        weight = prod((p - 1) // 2 for p in prefix if d % p)
        k = (3 * d * CUTOFF + 4) // 4
        hits = root(multiplier(d, 2, 3) * k, 3)
        for h in (1, 2, 3, 6):
            g = d * h
            constant = multiplier(2 * g, 1, 5)
            for b in divisors(g):
                hits += root(constant * (b + (g // b) * CUTOFF), 5)
                hits += (root(constant * (4 * b * g * CUTOFF + 1), 5) + 1) // 2

            # Allocate each odd factor to k or a, then split k in two.
            r = sum(d % p == 0 for p in prefix) + int(h % 3 == 0)
            hits += (1 + int(h % 2 == 0)) * (5 * 3**r + 4**r)
        lost += weight * hits
    return lost


def replay(cases, workers):
    scratch = HERE / ".scratch"
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as tmp:
        binary = Path(tmp) / "sieve"
        subprocess.run(["c++", "-std=c++17", "-O3", str(HERE / "sieve.cpp"), "-o", str(binary)], check=True)

        def compare(case):
            prefix, limit = case
            line = " ".join(map(str, (limit, *prefix))) + "\n"
            output = subprocess.run([binary], input=line, text=True, stdout=subprocess.PIPE, check=True)
            return tuple(map(int, output.stdout.split()))

        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(compare, cases))


def read_rows():
    with TABLE.open(encoding="utf-8") as file:
        return [tuple(int(r[key]) for key in COLUMNS[2:] if r[key]) for r in csv.DictReader(file)]


def verify(cases, rows):
    output = io.StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow(COLUMNS)
    checked = 0
    exact = {}
    for (prefix, limit), row in zip(cases, rows, strict=True):
        base, tail, coarse, partial, weighted, union, *counts = row
        if base != squares(prefix) or min(row) < 0:
            raise ValueError(f"Invalid square count or comparison for {prefix}")
        if limit == CUTOFF:
            if tail != tail_loss(prefix):
                raise ValueError(f"Tail bound differs for {prefix}")
            lower = base * (CUTOFF - 1) - tail
            if TARGET * lower <= 24 * prod(prefix) * CUTOFF:
                raise ValueError(f"Tail bound insufficient for {prefix}")
        elif tail:
            raise ValueError(f"Unexpected infinite tail for {prefix}")

        n = bisect_right(PRIMES, limit) - bisect_right(PRIMES, prefix[-1])
        if n != coarse + partial + weighted + union + len(counts) // 2:
            raise ValueError(f"Comparison total differs for {prefix}")
        checked += n
        if len(counts) not in (0, 2, 4):
            raise ValueError(f"Unexpected full comparison for {prefix}")
        for q, count in zip(counts[::2], counts[1::2]):
            if q <= prefix[-1] or q > limit or q not in PRIMES:
                raise ValueError("Invalid final prime")
            exact[prefix + (q,)] = count
        table.writerow((" ".join(map(str, prefix)), limit, *row, *[""] * (4 - len(counts))))

    if len(cases) != 29 or checked != 29340 or len(exact) != 3:
        raise ValueError("Unexpected comparison size")
    for ps, count in exact.items():
        score = Fraction(24 * prod(ps), count)
        if ps == tuple(PRIMES[2:10]):
            if score != TARGET:
                raise ValueError("Incumbent differs")
        elif score >= TARGET:
            raise ValueError(f"Challenger {ps} matches or beats the target")
    if tuple(PRIMES[2:10]) not in exact:
        raise ValueError("Missing incumbent")
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without rewriting")
    parser.add_argument("--bounds-only", action="store_true", help="audit the table and infinite tails only")
    parser.add_argument("--jobs", type=int, default=2, help="concurrent prefix checks")
    args = parser.parse_args()
    cases = list(prefixes())
    rows = read_rows() if args.bounds_only else replay(cases, args.jobs)
    result = verify(cases, rows)
    if args.check or args.bounds_only:
        if TABLE.read_text(encoding="utf-8") != result:
            raise SystemExit("Results differ from the recorded comparison")
    else:
        TABLE.write_text(result, encoding="utf-8")
    if args.bounds_only:
        print("Verified the candidate list, three infinite tails and table totals. Finite sieve skipped.")
    else:
        print("Verified all 29,340 finite comparisons and three infinite tails. Unique optimum through 29.")


if __name__ == "__main__":
    main()
