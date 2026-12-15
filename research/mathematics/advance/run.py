"""Find the best seven-prime polynomial sieve for 4/n and compare two extensions."""

import argparse
import csv
import hashlib
import io
import sys
from array import array
from collections import Counter
from fractions import Fraction
from functools import cache, lru_cache
from itertools import combinations
from math import gcd, prod
from pathlib import Path

BASE = (5, 7, 11, 13, 17, 19, 23)
BASE_COUNTS = (2, 6, 34, 192, 1507, 13380, 147348)
TABLE = Path(__file__).with_name("results.csv")
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def prime(n):
    if n < 2:
        return False
    if n >= 2**68:
        raise ValueError("Outside the verified primality range")
    for p in BASES:
        if n % p == 0:
            return n == p
    # The first twelve prime bases suffice below 2^68, see the proof.
    d = n - 1
    while d % 2 == 0:
        d //= 2
    for p in BASES:
        x = pow(p, d, n)
        if x == 1:
            continue
        exponent = d
        while x != n - 1:
            exponent *= 2
            if exponent == n - 1:
                return False
            x = x * x % n
    return True


def split(n):
    for p in BASES:
        if n % p == 0:
            return p
    for c in range(1, 65):
        x = y = 2
        g = 1
        while g == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            g = gcd(x - y, n)
        if g < n:
            return g
    raise ArithmeticError(f"Pollard rho failed to split {n}")


@lru_cache(maxsize=32768)
def factors(n):
    if n == 1:
        return ()
    if prime(n):
        return (n,)
    d = split(n)
    return factors(d) + factors(n // d)


@lru_cache(maxsize=16384)
def divisors(n):
    result = [1]
    for p, e in Counter(factors(n)).items():
        result += [d * p**j for d in result for j in range(1, e + 1)]
    return result


@cache
def roots_by_prime(p):
    return {i * i % p: i for i in range(1, (p + 1) // 2)}


def roots(value, a):
    """Both signs at every prime of the odd squarefree modulus a."""
    partial = [0]
    for p in factors(a):
        x = roots_by_prime(p).get(value % p)
        if x is None:
            return []
        y = x * (a // p) * pow(a // p, -1, p)
        partial = [t + z for t in partial for z in (y, -y)]
    return partial


@lru_cache(maxsize=256)
def direct(m, restrict):
    """All congruences whose period, after adjoining 24, is exactly 24m."""
    hits = set()
    a = m if m % 4 == 3 else 3 * m
    k = (a + 1) // 4
    for q in divisors(k * k):
        if restrict:
            g = gcd(k, q)
            b, c = q // g, k // g
            if gcd(c, k // (b * c)) != 1:
                continue
        r = -q * pow(k, -1, a) % a
        if (r - 1) % (a // m) == 0:
            hits.add(r % m)

    for h in (1, 2, 3, 6):
        w = 4 * h
        g = h * m
        for b in divisors(g):
            if b * b <= g:
                for e in divisors(b + g // b):
                    if (e + 1) % w == 0:
                        hits.add(-e % m)
                        hits.add(-pow(e, -1, m) % m)
            for f in divisors(4 * g * b + 1):
                if (f + 1) % w == 0:
                    hits.add(-f % m)

        for a in divisors(g):
            if a % 2 == 0 or a == 1:
                continue
            k = g // a
            z = 4 * k * pow(4 * k, -1, a)
            for b in divisors(k):
                r = -a - 4 * b * k
                if (r - 1) % w == 0:
                    hits.add(r % m)
                r = -a - z * (k // b) * pow(b, -1, a)
                if (r - 1) % w == 0:
                    hits.add(r % m)
                for x in roots(-4 * b * k, a):
                    r = -a + z * x
                    if (r - 1) % w == 0:
                        hits.add(r % m)
    return hits


@lru_cache(maxsize=16)
def prefixes(primes, restrict):
    if not primes:
        return [0]
    return list(survivors(primes, restrict))


def survivors(primes, restrict=False):
    """Represent a class by its residue mod m, leaving the condition mod 24 implicit."""
    q = primes[-1]
    m = prod(primes[:-1])
    inverse = pow(m, -1, q)
    masks = []
    for d in divisors(m):
        forbidden = {}
        for r in direct(d * q, restrict):
            t = r % d
            forbidden[t] = forbidden.get(t, 0) | (1 << (r % q))
        if forbidden:
            masks.append((d, forbidden))

    for r in prefixes(primes[:-1], restrict):
        available = (1 << q) - 2
        for d, forbidden in masks:
            available &= ~forbidden.get(r % d, 0)
        while available:
            bit = available & -available
            x = bit.bit_length() - 1
            yield r + m * ((x - r) * inverse % q)
            available ^= bit


def residues(primes, restrict=False):
    m = prod(primes)
    inverse = pow(m, -1, 24)
    return sorted(r + m * ((1 - r) * inverse % 24) for r in survivors(primes, restrict))


def digest(values):
    data = array("Q", values)
    if data.itemsize != 8:
        raise ValueError("Expected 64-bit unsigned integers")
    if sys.byteorder == "big":
        data.byteswap()
    return hashlib.sha256(data).hexdigest()


def squares(primes):
    return prod((p - 1) // 2 for p in primes)


def ceiling(primes):
    return Fraction(24 * prod(primes), squares(primes))


def contenders(target):
    # For larger final primes, even the smallest six other primes fail the bound.
    cutoff = next(p for p in range(24, 200) if prime(p) and ceiling(BASE[:-1] + (p,)) < target)
    pool = [p for p in range(5, cutoff) if prime(p)]
    return [s for s in combinations(pool, 7) if ceiling(s) >= target]


def retained(h, q):
    if h % 4:
        d, remainder = divmod(q + 1, 4 * h)
        return not remainder and gcd(h, d) == 1
    if (q + 1) % 4:
        return False
    valuations = Counter(factors((q + 1) // 4))
    return all(valuations[p] >= e or 2 * valuations[p] == e
               for p, e in Counter(factors(h // 4)).items())


def verify_density():
    checked = slopes = affected = 0
    for q in range(3, 32768, 2):
        if not prime(q):
            continue
        direct_hits = set()
        if q % 4 == 3:
            k = (q + 1) // 4
            soluble = set()
            for b in divisors(k):
                for c in divisors(k // b):
                    h = c * pow(b, -1, q) % q
                    soluble.add(h)
                    if gcd(b, c) == gcd(c, k // (b * c)) == 1:
                        direct_hits.add(h)

            powers = Counter(factors(k))
            missed = soluble - direct_hits
            repeated = {p for p, e in powers.items() if e > 1}
            if bool(missed) != bool(repeated) or not repeated <= missed:
                raise ValueError(f"Squarefree criterion failed for Q={q}")
            if 2 * len(soluble) < 1 + prod(2 * e + 1 for e in powers.values()):
                raise ValueError(f"Too few soluble residues for Q={q}")
            if len(direct_hits) > prod(e + 2 for e in powers.values()):
                raise ValueError(f"Too many retained residues for Q={q}")
            if q == 21599 and (len(soluble), len(direct_hits)) != (221, 96):
                raise ValueError("Residue counts disagree at Q=21599")
            slopes += 1
            affected += bool(missed)
        for h in range(1, 257):
            if h % q == 0 or q <= max(h - 4, (h - 1)**2 // 4 - h):
                continue
            if retained(h, q) != (h % q in direct_hits):
                raise ValueError(f"Prime slope mismatch for h={h}, Q={q}")
            checked += 1
    if (checked, slopes, affected) != (727329, 1765, 772):
        raise ValueError("Unexpected number of prime slope tests")


def verify():
    m = 120120
    previous = TABLE.parent.parent / "extensions.csv"
    with previous.open(encoding="utf-8") as file:
        expected = sorted(int(r["residue"]) for r in csv.DictReader(file)
                          if int(r["modulus"]) == m and r["mode"] in ("square", "open"))
    if residues(BASE[:4]) != expected:
        raise ValueError("Mismatch with the earlier residue list")
    if residues(BASE[:4], True) != sorted(expected + [2641, 36961]):
        raise ValueError("Unexpected effect of the additional restriction in (14a)")
    for r in (2641, 36961):
        for t in range(4):
            p = m * t + r
            a = (2 * p + 9) // 143
            x, y, z = 36 * p, 4 * a * p, 18 * a
            if 4 * x * y * z != p * (x * y + x * z + y * z):
                raise ValueError("Invalid (14a) identity")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without rewriting")
    args = parser.parse_args()
    verify()
    verify_density()
    output = io.StringIO()
    table = csv.writer(output, lineterminator="\n")
    table.writerow(("primes", "period", "unit_squares", "survivors", "sha256"))
    target = Fraction(24 * prod(BASE), BASE_COUNTS[-1])
    candidates = contenders(target)
    if len(candidates) != 24 or candidates[0] != BASE:
        raise ValueError("Unexpected list of seven-prime contenders")
    gaps = {}
    sets = [BASE[:k] for k in range(1, 7)] + candidates + [BASE + (p,) for p in (29, 31)]
    for primes in sets:
        period = 24 * prod(primes)
        values = residues(primes)
        count = len(values)
        if primes == BASE[:len(primes)] and count != BASE_COUNTS[len(primes) - 1]:
            raise ValueError(f"Published prefix count differs for {primes}")
        if count < squares(primes):
            raise ValueError("Violated the square obstruction")
        gaps[primes] = Fraction(period, count)
        table.writerow((" ".join(map(str, primes)), period, squares(primes), count, digest(values)))
    if any(gaps[s] >= target for s in candidates[1:]):
        raise ValueError("Seven-prime maximum is not unique")
    if gaps[BASE + (29,)] <= gaps[BASE + (31,)]:
        raise ValueError("Extension by 29 did not win")
    if args.check:
        if TABLE.read_text(encoding="utf-8") != output.getvalue():
            raise SystemExit("Recomputed results differ from the table")
    else:
        TABLE.write_text(output.getvalue(), encoding="utf-8")
    print(f"Checked {len(candidates)} contenders. Unique optimum {BASE}. Extension by 29 beats 31.")


if __name__ == "__main__":
    main()
