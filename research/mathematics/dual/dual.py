"""Enumerate the two short vectors and recover the reduced forms on their plane."""
import runpy
from math import gcd, isqrt
from pathlib import Path

from lattice import plane

BATCH = runpy.run_path(str(Path(__file__).resolve().parents[1] / "batch/batch.py"))


def powers(bound):
    return (1 << k for k in range(bound.bit_length()))


def axis(limit, split):
    for u in range(1, limit // (split + 1) + 1):
        for z in range(1, 4*limit // (3*u) + 1, 2):
            if gcd(z, u) != 1:
                continue
            d0 = -pow(4*u*u, -1, z) % z
            first = split + 1
            for d in range(first + (d0-first) % z, limit // u + 1, z):
                other = (4*d*u*u + 1) // z
                yield u, d, min(z, other), max(z, other)


def vectors(a, c, top):
    for x in range(1, isqrt(2*top // a) + 1):
        for y in range(1, isqrt(2*top // c) + 1):
            if gcd(x, y) == 1:
                yield x, y
                yield x, -y


def forms(a, c, low, high, x, y, i, j):
    xx, xy, yy = x*x, 2*x*y, y*y
    jj, ij, ii = j*j, -2*i*j, i*i
    limits = [
        (-1, 0, 0, -a), (1, 0, 0, 2*a-1),
        (-1, 2, 0, 0), (-1, -2, 0, 0), (1, 0, -1, 0),
        (-xx, -xy, -yy, -low), (xx, xy, yy, 2*low-1),
        (xx-jj, xy-ij, yy-ii, 0), (jj, ij, ii, high),
    ]
    yield from plane(x*j, y*j - x*i, -y*i, c, 2*c - 1, limits)


def off_axis(limit, split):
    for a in powers(isqrt(4*limit // 3)):
        for c in powers(4*limit // (3*a)):
            if c < a or 4*a*c <= split:
                continue
            minimum = max(split+1, (3*a*c+3)//4)
            top = limit // minimum
            product = 4*limit**2 // minimum + 1
            for low in powers(isqrt(product)):
                high = product // low
                if 2*(2*low - 1) < c or 2*high < c:
                    continue
                for x, y in vectors(a, c, 2*low-1):
                    if a*x*x + c*y*y > 2*(2*low-1):
                        continue
                    for i, j in vectors(c, a, high):
                        if c*i*i + a*j*j > 2*high:
                            continue
                        # Choose the sign of the second vector by the positive dot product.
                        dot = x*i + y*j
                        if dot % 2 or dot == 0 or abs(dot) > 2*top:
                            continue
                        if dot < 0:
                            i, j = -i, -j
                        u = abs(dot) // 2
                        for A, B, C in forms(a, c, low, high, x, y, i, j):
                            d = A*C - B*B
                            if d > split and u*d <= limit:
                                yield u, d, A*x*x + 2*B*x*y + C*y*y, C*i*i - 2*B*i*j + A*j*j


def cutoff(n, balanced=False):
    if balanced:
        power = n*n * ((2*n - 1).bit_length()**6)
        ceiling = isqrt(n)
        if ceiling**5 <= power:
            return ceiling
        low, high = 0, ceiling
    else:
        power = n*n
        low, high = 0, n + 1
    while low + 1 < high:
        mid = (low + high) // 2
        if mid**5 <= power:
            low = mid
        else:
            high = mid
    return high if balanced and low**5 != power else low


def type_i(limit, balanced=False):
    while limit:
        split = cutoff(limit, balanced)
        for generate in (BATCH["small_d"], axis, off_axis):
            for u, d, e, f in generate(limit, split):
                if u*d > limit // 2:
                    yield u, d, e, f
        limit //= 2


if __name__ == "__main__":
    import argparse
    from functools import partial

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("limit", type=int)
    parser.add_argument("--balanced", action="store_true")
    args = parser.parse_args()
    pairs = partial(type_i, balanced=args.balanced)
    solutions = BATCH["solve"](args.limit, pairs)
    print("Unresolved primes", [p for p in BATCH["primes"](args.limit) if solutions[p] is None])
