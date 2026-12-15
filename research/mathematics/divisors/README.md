# A divisor test for three unit fractions on odd progressions

**We found an infinite family of counterexamples to a coprimality condition as printed in [Proposition 3 of a 2014 preprint](https://arxiv.org/pdf/1406.6307#page=6).** The condition can exclude valid identities for 4/n. The Erdős–Straus conjecture itself remains open.

[Read the six-page proof](note.pdf) · [LaTeX source](note.tex) · [Divisor table](divisors.csv) · [Density proof and checks](../advance/density.md)

## A small example

Take p = 15t + 7 and A = 2t + 1. For every integer t ≥ 0,

```text
4/p = 1/(4p) + 1/(4pA) + 1/(2A).
```

Multiplying both sides by 4pA gives 16A = A + 1 + 2p. But only equation (14a) in the printed list can work at odd slope. Its modulus m = 4BCD−1 must divide 15 and also divide 2B−C. Since |2B−C| < m, C = 2B. The printed coprimality of B and C forces B = 1, C = 2. Coprimality of C and D then makes D odd, requiring m ≡ 7 mod 16. No divisor of 15 meets that condition.

This is a discrepancy in the statement. We have no evidence that the paper's implementation imposed the extra restriction.

## A general criterion

Fix h ≥ 1 and an odd Q > 1. Choose b so that hb ≡ −1 mod Q. We ask for a single identity for 4/(Qt+b) using three denominators in ℤ[t] with positive leading coefficients. The [earlier classification](https://arxiv.org/pdf/1107.1010#page=8) contains the underlying family. Our reduction gives a single congruence on a divisor of Q and a finite list of exceptions depending only on h.

* If 4 does not divide h, set L = 4h.
* Otherwise take the largest positive s such that 4s² divides h and set L = h/s.

An identity exists precisely when Q has a divisor congruent to −1 modulo L or has one of the extra divisors constructed on page 3. No extra divisor exceeds the larger of h−4 and ⌊(h−1)²/4⌋−h. For h = 2 a divisor congruent to 7 modulo 8 is necessary and sufficient. For h = 13 the rule accepts a divisor congruent to 51 modulo 52, or a factor of 3 or 23.

## How often does the printed condition matter?

For a prime Q = 4k−1, at least one valid residue is lost **exactly when k has a prime square factor**. This affects 772 of 1,765 such primes below 32,768. In the limit it affects 1 − 3𝒜/2 ≈ 43.9066% of primes in that progression, with 𝒜 the product defining Artin’s constant. Each prime gets equal weight. At some primes the condition can exclude almost every solvable residue.

## Reproduce

Run `python3.12 -I run.py --check` here. It compares all positive factorizations for direct moduli through 65,535 against the bounded construction for h from 1 to 256, and checks the resulting identities. Run `python3.12 -I ../advance/run.py --check` for the density and [seven-prime sieve](../advance/README.md) checks. To rebuild the note, run `tectonic note.tex`.

The proof has been checked internally. Priority and independent peer review remain open.
