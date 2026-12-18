"""Check the finite local-unitary comparison by merging ordered Schmidt spectra."""

from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import product
from math import comb

SOURCE = [3] * 6 + [5] * 8
TARGET = [2] + [4] * 12
LIMIT = 191


def check_state(exponents):
    weights = [Fraction(1, 1 << k) for k in exponents]
    mean = sum(p * k for p, k in zip(weights, exponents))
    variance = sum(p * (k - mean) ** 2 for p, k in zip(weights, exponents))
    if (sum(weights), mean, variance) != (1, Fraction(7, 2), Fraction(3, 4)):
        raise ValueError("Unexpected normalization or information moments")


def four_copies():
    source = sorted(map(sum, product(SOURCE, repeat=4)))
    target = sorted(map(sum, product(TARGET, repeat=4)))
    # Unmatched terms pair with zeros. Here every sum of exponents is even.
    score = sum(Fraction(1, 1 << ((p + q) // 2)) for p, q in zip(source, target))
    if score != Fraction(124917, 131072) or score**2 <= Fraction(8, 9):
        raise ValueError("Four-copy comparison failed")
    return score


def runs(exponents, copies):
    large = exponents.count(min(exponents))
    small = len(exponents) - large
    return [comb(copies, j) * large ** (copies - j) * small**j for j in range(copies + 1)]


def overlap(source, target):
    """Integer numerator after factoring out 1 / sqrt(32^n 16^m)."""
    a, b = source.copy(), target.copy()
    n, m = len(a) - 1, len(b) - 1
    i = j = total = 0
    while i <= n and j <= m:
        count = min(a[i], b[j])
        total += count << (n - i + m - j)
        a[i] -= count
        b[j] -= count
        if not a[i]:
            i += 1
        if not b[j]:
            j += 1
    return total


def main():
    check_state(SOURCE)
    check_state(TARGET)
    direct = four_copies()
    print(f"F(4,4) = {direct} > 2√2/3")
    targets = {m: runs(TARGET, m) for m in range(1, 2 * LIMIT + 1)}
    comparisons = 0
    for n in range(1, LIMIT + 1):
        source = runs(SOURCE, n)
        # Scale the row to a common denominator sqrt(32^n 16^(2n)).
        denominator = 1 << (13 * n)
        scores = {m: overlap(source, targets[m]) << (2 * (2 * n - m))
                  for m in range(1, 2 * n + 1)}
        comparisons += len(scores)
        best = max(scores.values())
        winners = [m for m, score in scores.items() if score == best]
        if winners != [n if n < LIMIT else 192]:
            raise ValueError(f"Unexpected optimizers at n={n}: {winners}")
        if 4 * best**2 <= denominator:
            raise ValueError(f"Cannot exclude m > 2n at n={n}")
        if n % 2 and 9 * best**2 > 8 * denominator:
            raise ValueError(f"Odd bound exceeded at n={n}")
        if n == 4 and Fraction(best**2, denominator) != direct**2:
            raise ValueError("Merged and enumerated spectra disagree")
        if n <= 8 or n == LIMIT:
            with localcontext() as ctx:
                ctx.prec = 40
                for m in sorted({n, *winners}):
                    fidelity = Decimal(scores[m]) / Decimal(denominator).sqrt()
                    print(f"F({n},{m}) = {fidelity:.18f}")
    print(f"{comparisons:,} pairs checked. Unique optimum m=n through 190, then m=192 at n=191.")


if __name__ == "__main__":
    main()
