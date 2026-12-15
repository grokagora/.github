"""Audit the polynomial sieve by crossing out k directly for n = 24k + 1."""

import csv
import hashlib
from functools import lru_cache
from math import gcd, prod
from pathlib import Path

from sympy import divisors, sqrt_mod


@lru_cache(maxsize=131072)
def factors(n):
    return tuple(map(int, divisors(n)))


@lru_cache(maxsize=131072)
def roots(d, f):
    return tuple(map(int, sqrt_mod(-d, f, all_roots=True)))


def congruences(period):
    # (14a) Enumerate B, C, D separately, without collapsing B/C to a divisor of (BCD)^2.
    for m in factors(period):
        if m % 4 != 3:
            continue
        bcd = (m + 1) // 4
        for b in factors(bcd):
            for c in factors(bcd // b):
                yield -b * pow(c, -1, m), m

    for ab in factors(period // 4):
        m = 4 * ab
        for a in factors(ab):
            b = ab // a

            # (14b), (15a)
            for e in factors(a + b):
                if e % 4 == 3 and gcd(e, m) == 1:
                    yield -e, m
                    yield -pow(e, -1, m), m

            # (14c) Here a = BD, b = E.
            if b % 4 == 3:
                for u in factors(a):
                    yield -b - 4 * u * a, m

            # (15c) Here a = B, b = D.
            for f in factors(m * a + 1):
                if f % 4 == 3:
                    yield -f, m

            # (15b) and (15d) share n = -F mod m. Solve the second
            # congruence by writing n = m*t - F before reducing to k.
            for f in factors(period // m):
                if f % 4 != 3:
                    continue
                inv = pow(m, -1, f)
                yield -f - m * inv * b * pow(a, -1, f), m * f
                for root in roots(b, f):
                    yield -f + m * inv * 2 * a * root, m * f


def audit(primes):
    size = prod(primes)
    remaining = bytearray(b'\x01') * size
    for p in primes:
        remaining[-pow(24, -1, p) % p::p] = bytes(size // p)
    for residue, modulus in congruences(24 * size):
        g = gcd(24, modulus)
        if (residue - 1) % g:
            continue
        step = modulus // g
        k = (residue - 1) // g * pow(24 // g, -1, step) % step
        remaining[k::step] = bytes(size // step)
    digest = hashlib.sha256()
    i = remaining.find(b"\x01")
    while i != -1:
        digest.update((24 * i + 1).to_bytes(8, "little"))
        i = remaining.find(b"\x01", i + 1)
    return 24 * size, remaining.count(1), digest.hexdigest()


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "advance/results.csv"
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    rows.append({"primes": "5 7 11 13 17 19 29 31", "period": 34880085240, "survivors": 2947221,
                 "sha256": "57d1b50deed589825df1edf1a7e93cd0700b7fe93644095a8a2472b3550f0482"})
    for row in sorted(rows, key=lambda x: -int(x["period"])):
        primes = tuple(map(int, row["primes"].split()))
        expected = (int(row["period"]), int(row["survivors"]), row["sha256"])
        result = audit(primes)
        if result != expected:
            raise SystemExit(f"{primes}: {result} differs from {expected}")
        print(row["primes"], *result, flush=True)
