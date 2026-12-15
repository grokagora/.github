"""Find and certify minimum covers within a finite family of unit-fraction formulas."""

import argparse
import csv
import io
from collections import defaultdict
from math import gcd, isqrt
from pathlib import Path

BASE = 840
FACTORS = (1, 11, 13, 17, 19, 23, 29)
CERTIFICATES = Path(__file__).with_name("certificates.csv")


def factors(n):
    small = [d for d in range(1, isqrt(n) + 1) if n % d == 0]
    return small + [n // d for d in reversed(small) if d * d != n]


def enumerate_covers(modulus, units):
    covers = {}
    for a in factors(modulus // 4):
        if a % 2 == 0:
            continue
        for b in factors(modulus // (4 * a)):
            candidates = units.intersection(range(-a % (4 * b), modulus, 4 * b))
            for c in factors(b):
                for e in range(3):
                    # Multiply the second divisibility test by four to eliminate x.
                    hits = {n for n in candidates if (n * n + 4 * n**e * b * c) % a == 0}
                    covers[a, b, c, e] = hits
    return covers


def minimum_cover(covers, reachable):
    remaining = reachable.copy()
    selected = []
    while remaining:
        formula = max(covers, key=lambda key: len(covers[key] & remaining))
        selected.append(formula)
        remaining -= covers[formula]

    # Pack mutually incompatible residues, starting with the least flexible.
    options = {n: set() for n in reachable}
    for formula, hits in covers.items():
        for n in hits:
            options[n].add(formula)
    witnesses = []
    blocked = set()
    for n in sorted(options, key=lambda r: (len(options[r]), r)):
        if blocked.isdisjoint(options[n]):
            witnesses.append(n)
            blocked.update(options[n])
    if len(witnesses) != len(selected):
        raise ValueError("Upper and lower bounds do not match")
    return selected, witnesses


def verify(modulus, units, covers, selected, witnesses):
    for a, b, c, e in covers:
        matches = 0
        for n in witnesses:
            if (n + a) % (4 * b) == 0 and (n * ((n + a) // 4) + n**e * b * c) % a == 0:
                matches += 1
        if matches > 1:
            raise ValueError("A formula covers two lower-bound witnesses")

    for a, b, c, e in selected:
        observed = set()
        for r in units:
            n = modulus + r
            x, remainder = divmod(n + a, 4)
            if remainder or x % b:
                continue
            d = n**e * b * c
            y, remainder = divmod(n * x + d, a)
            if remainder:
                continue
            z, remainder = divmod(n * x * y, d)
            if remainder or 4 * x * y * z != n * (x * y + x * z + y * z):
                raise ValueError(f"Invalid decomposition for {n}")
            observed.add(r)
        if observed != covers[a, b, c, e]:
            raise ValueError(f"Residue mismatch for {(a, b, c, e)}")


def extensions(modulus, candidates):
    solutions = {}
    for (a, b, c, e), hits in enumerate_covers(modulus, candidates).items():
        for r in hits:
            solutions.setdefault(r, ("shift", a, b, b * c, e, 0))

    for b in factors(modulus // 4):
        by_shift = defaultdict(list)
        for r in candidates - solutions.keys():
            by_shift[-r % (4 * b)].append(r)
        for q in factors(b * b):
            # Cancel the common linear factors before imposing periodicity.
            for e, j, limit in ((2, 0, 4 * q + 1), (1, 1, b + q), (0, 1, modulus // (4 * b))):
                for a in factors(limit):
                    for r in by_shift.get(a % (4 * b), ()):
                        if e == 0 and (b * r + q) % a:
                            continue
                        solutions.setdefault(r, ("shift", a, b, q, e, j))

    for a in factors(modulus):
        if a % 4 != 3:
            continue
        k = (a + 1) // 4
        for q in factors(k * k):
            for r in candidates - solutions.keys():
                if (k * r + q) % a == 0:
                    solutions[r] = ("scale", a, k, q, 0, 0)
    return solutions


def verify_extension(n, formula):
    mode, a, b, q, e, j = formula
    x = (n + a) // 4 if mode == "shift" else b * n
    s = n * x if mode == "shift" else x
    d = n**e * (x // b)**j * q
    other, remainder = divmod(s * s, d)
    y, ry = divmod(s + d, a)
    z, rz = divmod(s + other, a)
    if x % b or remainder or ry or rz or min(x, y, z) < 1:
        raise ValueError(f"Non-integral or non-positive denominator at {n}")
    if 4 * x * y * z != n * (x * y + x * z + y * z):
        raise ValueError(f"Invalid extension at {n}")


def check_extensions(misses, check):
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("modulus", "residue", "mode", "a", "b", "q", "e", "j"))
    for modulus, expected in ((9240, 34), (120120, 192)):
        candidates = {n for r in misses for n in range(r, modulus, 9240) if gcd(n, modulus) == 1}
        solutions = extensions(modulus, candidates)
        remaining = candidates - solutions.keys()
        squares = {n * n % modulus for n in range(modulus) if gcd(n, modulus) == 1}
        if len(remaining) != expected or not squares <= remaining:
            raise ValueError(f"Unexpected exceptions modulo {modulus}")
        print(f"{modulus}: {len(solutions)} of {len(candidates)} additional classes covered, "
              f"{len(remaining)} unresolved including {len(squares)} squares")
        for r in sorted(candidates):
            if r in remaining:
                writer.writerow((modulus, r, "square" if r in squares else "open", "", "", "", "", ""))
                continue
            formula = solutions[r]
            for i in range(7):
                verify_extension(r + modulus * i, formula)
            writer.writerow((modulus, r, *formula))

    path = CERTIFICATES.with_name("extensions.csv")
    if check:
        if path.read_text(encoding="utf-8") != output.getvalue():
            raise SystemExit("Extended formula table differs from the search")
    else:
        path.write_text(output.getvalue(), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without rewriting")
    args = parser.parse_args()
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(("modulus", "a", "b", "c", "e", "witness"))
    print("modulus  units  baseline_misses  misses  formulas")
    baseline = {n * n % BASE for n in range(BASE) if gcd(n, BASE) == 1}
    for factor in FACTORS:
        modulus = BASE * factor
        units = {n for n in range(1, modulus) if gcd(n, modulus) == 1}
        covers = enumerate_covers(modulus, units)
        reachable = set.union(*covers.values())
        selected, witnesses = minimum_cover(covers, reachable)
        verify(modulus, units, covers, selected, witnesses)
        if modulus == 9240:
            exceptions = units - reachable
        if factor == 1 and units - reachable != baseline:
            raise ValueError("Unexpected exceptions modulo 840")
        misses = sum(n % BASE in baseline for n in units)
        print(f"{modulus:7} {len(units):6} {misses:16} {len(units - reachable):7} {len(selected):9}")
        for formula in selected:
            (witness,) = covers[formula].intersection(witnesses)
            writer.writerow((modulus, *formula, witness))

    check_extensions(exceptions, args.check)
    if args.check:
        if CERTIFICATES.read_text(encoding="utf-8") != output.getvalue():
            raise SystemExit("Published certificates differ from the search")
    else:
        CERTIFICATES.write_text(output.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
