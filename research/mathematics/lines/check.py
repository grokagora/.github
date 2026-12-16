"""Check the exact mass, full-line limits and, optionally, all 301 late stages."""

import argparse
import hashlib
import math
import os
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
N = 96
UNIT = 100000
SCALE = Fraction(100000073, 10**8)
PREVIOUS = Fraction(12948729704808197407, 8257536000000000000)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(name, digest):
    data = (HERE / name).read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"Changed file {name}")
    return [list(map(int, row.split())) for row in data.splitlines()]


def chord(h, a, b, c):
    """Integrate over x and divide by b, on the line by = ax + c."""
    stride = abs(a)
    total = 0
    for i in range(N * stride):
        j = (2 * stride * c + a * (2 * i + 1)) // (2 * stride * b)
        if 0 <= j < N:
            total += h[i // stride][j]
    return Fraction(total, N * UNIT * b * stride)


def capacity(h):
    axis = max(Fraction(sum(row), N * UNIT) for row in h)
    for b in range(1, 5):
        peak = max(chord(h, a, b, c)
                   for a in range(-b, b + 1) if a and math.gcd(a, b) == 1
                   for c in range(-N * max(a, 0), N * (b - min(a, 0)) + 1))
        if b == 1:
            require(SCALE * max(axis, peak) < 2, "Height one")
        else:
            require(peak < Fraction(8, 5), f"Height {b}")
    require(max(map(max, h)) < 8 * UNIT, "Height five and above")
    nearby = [Fraction(sum(h[90]), N * UNIT)]
    nearby.extend(chord(h, 1, 1, c) for c in (-1, 0, 1))
    nearby.extend(chord(h, -1, 1, c) for c in (181, 182))
    require(max(nearby) < Fraction(8, 5), "Height one near patch")
    require(SCALE * (Fraction(8, 5) + Fraction(4, 2 * N)) < 2, "Late increment")


def check():
    base = rows("base.dat", "f1a6d53554df77e30b2fc91056174dcd0058b105259b0fb18fa77b19f2109a8c")
    require(base[0] == [N] and len(base) == 2*N + 2, "Table dimensions")
    h, clock = base[1:N+1], base[N+1:]
    for table in (h, clock):
        require(all(len(row) == len(table) for row in table), "Non-square table")
        require(table == list(map(list, zip(*table))), "Asymmetry")
    require(min(map(min, h)) >= 0 and sum(map(sum, h)) == 1445165795, "Base mass")
    require(3 * SCALE**2 < Fraction(303964, 10**6) * Fraction(314159265, 10**8)**2, "Scale")
    capacity(h)
    stages = rows("sweep.tsv", "0aa736093e00f9780e55c7810cc41b450c4df572074cfcdded852a3151c40e15")
    seen = set()
    increment = 0
    for i, j, gain in stages:
        require(0 <= j <= i < 32 and 0 < gain <= 4*UNIT, "Invalid cell")
        for tile in {(i, j), (j, i)}:
            require(tile not in seen, "Repeated cell")
            seen.add(tile)
            increment += gain
    require(len(stages) == 301 and len(seen) == 578, "Cell count")
    mass = SCALE * Fraction(sum(map(sum, h)) * 64**2 + increment, N**2 * UNIT * 64**2)
    require(mass == Fraction(591943474096520644013, 377487360000000000000), "Mass")
    require(mass > Fraction(15681146889, 10**10) > PREVIOUS, "Comparison")
    print(f"Line capacities passed. Mass {mass}, gain {mass-PREVIOUS}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--late", action="store_true", help="compile and run the late angular check")
    args = parser.parse_args()
    check()
    if args.late:
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "envelope"
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O3", "-ftrapv",
                            "-Wall", "-Wextra", "-Werror", HERE / "envelope.cpp", "-o", binary],
                           check=True)
            subprocess.run([binary, HERE / "base.dat", HERE / "sweep.tsv"], check=True)
