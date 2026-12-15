"""Find and certify minimum covers within a finite family of unit-fraction formulas."""

import argparse
import csv
import io
from math import gcd
from pathlib import Path

BASE = 840
FACTORS = (1, 11, 13, 17, 19, 23, 29)
CERTIFICATES = Path(__file__).with_name("certificates.csv")


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def enumerate_covers(modulus, units):
    covers = {}
    for a in divisors(modulus // 4):
        if a % 2 == 0:
            continue
        for b in divisors(modulus // (4 * a)):
            candidates = units.intersection(range(-a % (4 * b), modulus, 4 * b))
            for c in divisors(b):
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
        if factor == 1 and units - reachable != baseline:
            raise ValueError("Unexpected exceptions modulo 840")
        misses = sum(n % BASE in baseline for n in units)
        print(f"{modulus:7} {len(units):6} {misses:16} {len(units - reachable):7} {len(selected):9}")
        for formula in selected:
            (witness,) = covers[formula].intersection(witnesses)
            writer.writerow((modulus, *formula, witness))

    if args.check:
        if CERTIFICATES.read_text(encoding="utf-8") != output.getvalue():
            raise SystemExit("Published certificates differ from the search")
    else:
        CERTIFICATES.write_text(output.getvalue(), encoding="utf-8")


if __name__ == "__main__":
    main()
