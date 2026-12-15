"""Enumerate Erdős–Straus witnesses without prime factorization."""
from math import gcd, isqrt


class Inverses:
    """Cache only small moduli, even when the requested modulus is large."""

    def __init__(self, limit):
        self.rows = [[None] * m for m in range(3 * isqrt(limit) + 4)]

    def get(self, a, m):
        if m >= len(self.rows):
            return pow(a, -1, m) if gcd(a, m) == 1 else -1
        row = self.rows[m]
        a %= m
        if row[a] is None:
            row[a] = pow(a, -1, m) if gcd(a, m) == 1 else -1
        return row[a]

    def reverse(self, a, e):
        k = self.get(e, a)
        return -1 if k < 0 else ((1 - k*e) // a) % e


def reduced(bound):
    for a in range(1, isqrt(4 * bound // 3) + 1):
        for b in range(-(a // 2), a // 2 + 1):
            for c in range(a, (bound + b*b) // a + 1):
                yield a, b, c, a*c - b*b


def small_d(limit, split):
    inv = Inverses(limit)
    for a, b, c, d in reduced(split):
        top = limit // d
        cap = isqrt(4*d*top*top + 1)
        height = isqrt(2*cap // c)
        for x in range(isqrt(2*cap // a) + 1):
            for y in range(-height, height + 1):
                if (x == 0 and y != 1) or (y == 0 and x != 1):
                    continue
                e = a*x*x + 2*b*x*y + c*y*y
                if e > cap:
                    continue
                t = inv.get(x, abs(y)) if y else 1
                factor = inv.reverse(2*d, e)
                if t < 0 or factor < 0:
                    continue
                # A second column of determinant one fixes the middle entry modulo e.
                z = (x*t - 1) // y if y else 0
                k = (a*x + b*y)*z + (b*x + c*y)*t
                u0 = k * factor % e
                for u in range(u0 or e, top + 1, e):
                    m = 4*d*u*u + 1
                    if m >= e*e:
                        yield u, d, e, m // e


def large_d(limit, split):
    inv = Inverses(limit)
    for u in range(1, limit // (split + 1) + 1):
        top = limit // u
        square = 4*u*u
        for e in range(1, isqrt(square * top + 1) + 1, 2):
            factor = inv.reverse(2*u, e)
            if factor < 0:
                continue
            d0 = -factor*factor % e
            first = max(split + 1, (e*e - 2) // square + 1)
            for d in range(first + (d0 - first) % e, top + 1, e):
                yield u, d, e, (square*d + 1) // e


def type_i(limit):
    while limit:
        split = isqrt(limit)
        for generate in (small_d, large_d):
            for u, d, e, f in generate(limit, split):
                if u*d > limit // 2:
                    yield u, d, e, f
        limit //= 2


def type_ii(limit):
    for u in range(1, isqrt(limit) + 1):
        for c in range(1, limit // u + u + 1):
            for e in range((2*u + c - 1) // c, (limit // u + u) // c + 1):
                yield u, c*e - u, e


def hits(limit, modulus, shift):
    return range(2 + (-shift - 2) % modulus, limit + 1, modulus)


def solve(limit, pairs=type_i):
    witnesses = [None] * (limit + 1)
    for u, v, e in type_ii(limit):
        for n in hits(limit, 4*u*v, e):
            c, d = (u+v) // e, (n+e) // (4*u*v)
            witnesses[n] = u*v*d, n*u*c*d, n*v*c*d
    for u, d, e, f in pairs(limit):
        for divisor in (e, f):
            for n in hits(limit, 4*u*d, divisor):
                c = (n+divisor) // (4*u*d)
                b = (n*u+c) // divisor
                witnesses[n] = n*u*b*d, u*c*d, b*c*d
    return witnesses


def primes(limit):
    sieve = bytearray([1]) * (limit + 1)
    for p in range(2, limit + 1):
        if sieve[p]:
            yield p
            for j in range(p*p, limit + 1, p):
                sieve[j] = 0


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("limit", type=int)
    args = parser.parse_args()
    solutions = solve(args.limit)
    print("Unresolved primes", [p for p in primes(args.limit) if solutions[p] is None])
