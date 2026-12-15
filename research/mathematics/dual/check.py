"""Audit signed floor sums, integer planes and complete Type I divisor sets."""
from math import isqrt
from random import Random

from dual import type_i
from lattice import floor_sum, plane


def check_planes():
    rng = Random(17)
    constraints = [(1, 0, 0, 9), (-1, 0, 0, 5), (0, 1, 0, 6), (0, -1, 0, 4), (1, -1, 2, 9)]
    for _ in range(5000):
        n, a, b, m = rng.randint(0, 200), rng.randint(-90, 90), rng.randint(-100, 100), rng.randint(1, 90)
        if floor_sum(n, a, b, m) != sum((a*t+b)//m for t in range(n)):
            raise ValueError(f"Incorrect floor sum at {n, a, b, m}")
        p, q, r = rng.choice((-19, -6, -2, -1, 1, 2, 7, 9)), rng.randrange(-9, 10), rng.randint(-9, 9)
        points = list(plane(p, q, r, -2, 7, constraints))
        direct = {(x, y, z) for x in range(-5, 10) for y in range(-4, 7) for z in range(-2, 8)
                  if x-y+2*z <= 9 and p*x+q*y+r*z == 1}
        if set(points) != direct or len(points) != len(direct):
            raise ValueError(f"Incorrect lattice at {p, q, r}")


def check_limit(n, balanced=False):
    direct = set()
    for u in range(1, n+1):
        for d in range(1, n//u + 1):
            m = 4*u*u*d + 1
            for e in range(1, isqrt(m) + 1):
                if m % e == 0:
                    direct.add((u, d, e, m // e))
    actual = set(type_i(n, balanced))
    if actual != direct:
        raise ValueError(f"Disagreement at {n}, example {next(iter(actual ^ direct))}")
    print(n, len(actual), flush=True)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    check_planes()
    for n in (1, 2, 3, 7, 9, 13, 16, 19, 32, 55, 64):
        check_limit(n)
        check_limit(n, balanced=True)
    if args.full:
        for n in (100, 170, 256, 512, 1000, 2048):
            check_limit(n)
