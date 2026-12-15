# The first period that doubles the 2025 mean gap

**The period J = 802,241,960,520 is uniquely optimal among all positive integer periods up to J.** The polynomial sieve leaves 31,620,848 primitive classes at J, giving a mean gap of 25,370.6656. Every smaller period has mean gap below 13,399 by the square obstruction alone. The best actual gap at a smaller period is 12,818.8942.

Here G = 25,878,772,920 is the [2025 verification paper’s period, §2](https://arxiv.org/pdf/2509.00128#page=2) and J = 31G. The unresolved density at J is **51.46% lower** than at G. A table listing all survivors would grow from 2,101,514 to 31,620,848 entries. The reduction concerns density per integer. It does not measure runtime or establish a higher numerical verification limit. The Erdős–Straus conjecture remains open.

## Definition and endpoint proof

For any positive integer M, consider all r in [1,M] coprime to M. Call r covered if 4/(Mt+r) is identically a sum of three reciprocals of polynomials in ℤ[t] with positive leading coefficients. Use one identity on the whole progression. Write R(M) for the uncovered residues and g(M) = M/|R(M)| for their mean gap. The comparison includes arbitrary prime powers and periods outside the standard multiples of 24.

Every square in the unit group is uncovered by the [square obstruction](../advance/README.md). Its proof uses only a primitive linear polynomial and applies to every M. Let H(M) count the unit squares. By the Chinese remainder theorem the bound M/H(M) is multiplicative. The factor at an odd prime power pᵉ is 2p/(p−1). Indeed, squaring has a kernel of order two since pᵉ divides (x−1)(x+1) only when it divides one factor. The corresponding factor at 2ᵉ is 1, 2, 4 or 8 for e = 0, 1, 2 or e ≥ 3. For e ≥ 3 the two even neighbors x−1,x+1 of an odd x have one valuation exactly one, so the four roots of unity are the two lifts of each sign modulo 2^(e−1).

The product of the first eleven odd primes is 3,710,369,067,405, larger than J. Each odd-prime factor in the bound decreases as p increases and is independent of the exponent.

- At most nine distinct odd primes give g(M) ≤ 2,800,733/216 < 12,967.
- With ten distinct odd primes, divisibility by 8 forces M ≥ 8 × 3 × 5 × ⋯ × 31 = J. Otherwise g(M) ≤ 86,822,723/6,480 < 13,399.

Thus the single count at J proves the endpoint theorem. In particular J is the first integer period with twice the mean gap at G or better. The endpoint comparison does not depend on enumerating the intermediate records.

## Independent count at J

The [prime-by-prime sieve](count.cpp) and a [separate segmented marking program](../check/segmented.py) agree on the complete residue list. The SHA-256 digest covers ascending residues, each encoded in eight little-endian bytes.

```text
56cca86963c4c53c990be21c6af6f61cabc3cd2d82c79678b4fb7fb983d1c348
```

Of the 31,620,848 survivors, 29,937,600 are unit squares and 1,683,248 are nonsquares.

## Every record from G through J

Only the following periods strictly increase the best mean gap in this range. They also give the unique maximizers for any upper limit between successive rows. Put F = 27,663,515,880, obtained by replacing 29 in G with 31.

| Period | Construction | Survivors | Mean gap |
| ---: | --- | ---: | ---: |
| 25,878,772,920 | G | 2,101,514 | 12,314.3471 |
| 51,757,545,840 | 2G | 4,141,115 | 12,498.4565 |
| 77,636,318,760 | 3G | 6,144,560 | 12,634.9680 |
| 82,990,547,640 | 3F | 6,562,499 | 12,646.1806 |
| 155,272,637,520 | 6G | 12,195,744 | 12,731.7069 |
| 165,981,095,280 | 6F | 13,008,600 | 12,759.3358 |
| 310,545,275,040 | 12G | 24,264,881 | 12,798.1372 |
| 465,817,912,560 | 18G | 36,375,508 | 12,805.8119 |
| 621,090,550,080 | 24G | 48,451,180 | 12,818.8942 |
| 802,241,960,520 | 31G | 31,620,848 | 25,370.6656 |

The [eight-prime comparison](../extension/README.md) favors G over F. The ranking reverses when both periods are multiplied by 3 or by 6. The choice of prime powers therefore changes which distinct primes give the best density.

### Why 250 candidates suffice

Apply the same square bound to any M ≤ J matching or exceeding g(G). At most eight odd primes give g(M) < 6,260. With nine, the power of 2 must be at least 8, and 3 must occur since the bound without it is below 8,933. With ten, the power of 2 must be at least 4. Omitting 3 in that case would give M ≥ 4 × 5 × 7 × ⋯ × 37 > J.

Consequently only these possibilities remain.

- M = 24kP, where P is a product of eight distinct primes above 3 and every prime factor of k divides 24P. Here k ≤ 30, since k = 31 would require P both minimal and divisible by 31.
- M = 12P with P a product of nine distinct primes above 3. The smallest such M is J/2, so any additional odd factor is impossible. The remaining even multiple is J itself.
- M = J.

This proves that no smaller period than G matches g(G). For the first two families, [the search](run.py) enumerates primes in increasing order. For each partial choice the smallest possible completion minimizes M and maximizes the square bound. Discard a branch only if this completion exceeds J or its bound falls strictly below an already attainable gap at that or a smaller period. The program uses a short list of such gaps and recomputes each one. The list includes no conjectured upper bounds.

There are [250 remaining periods](results.csv), including 21 of the form 12P. The program counts each exactly, compares ratios by integer cross multiplication and rejects ties at a running maximum. The record search does not use any optimality claim from the earlier eight-prime calculation.

## How to check every survivor count

For M divisible by 12 put B = gcd(M,24). Only r ≡ 1 mod B can survive. For r ≡ 2 mod 3 take the denominators n, (n+1)/3 and n(n+1)/3 with n = Mt+r. For r ≡ 3 mod 4 use (n+1)/4 and n(n+1)/4, splitting one reciprocal in two. If 8 divides M and r ≡ 5 mod 8, put x = (n+3)/4 and take x, nx and nx/2.

The [seven-congruence derivation](../advance/README.md) applies to these remaining classes with one change in the bookkeeping. In (14c), (15b) and (15d), always enforce gcd(a,k) = 1. This follows from the unit condition and n ≡ −a mod 4k. For (15d), the divisibility of a into G² and 2rG in that derivation forces a to divide G even with repeated prime factors, since gcd(a,2r) = 1. No squarefree hypothesis is needed. Solve the quadratic congruence by trying all residues at each relevant prime power and combining roots by the Chinese remainder theorem.

Write n = 1 + Bt and m = M/B. A test n ≡ −u mod L with L dividing M is compatible exactly when h = gcd(L,B) divides u+1. Then its test on t is

```text
t ≡ −((u+1)/h) × (B/h)⁻¹ mod d,    d = L/h.
```

When m increases to mq for a prime q, enumerate the d dividing mq that do not divide m. For each such d examine L = hd for every h dividing B with gcd(L,B) = h. This accounts for every newly available congruence.

Let v be the largest power of q dividing m, allowing v = 1. For an old t, its q lifts t+jm give every possible digit floor((t+jm)/v) mod q exactly once because m/v is a unit modulo q. The new tests are grouped by residue mod d/q, with forbidden digits stored in a bit mask. Also discard the nonunit digit on first introducing a prime above 3. Count all remaining digits. Once the distinct primes are fixed, every lift of a unit square stays a unit square, since the base period already contains 8 when the exponent of 2 will increase. The program then carries these classes as a count and individually lifts only nonsquares.

The largest divisor argument is bounded by J²/4+1 = 160,898,040,804,743,309,667,601, below 2⁷⁸. The first twelve prime bases suffice for deterministic primality testing in this range by [Theorem 1.1 on simultaneous strong pseudoprimes](https://arxiv.org/pdf/1509.00864#page=2). Pollard rho finds factors. For large moduli, splitting one operand at 40 bits keeps the modular multiplication intermediates below 2¹²⁰.

## Reproduce

Run from this directory with Python 3.12 and a C++17 compiler supporting unsigned 128-bit integers. The full check uses standard libraries and includes the digest at J.

```sh
python3.12 -I run.py --check --jobs 3
```

The following shorter audit regenerates the candidate list and checks the recorded rankings. It reuses the survivor counts.

```sh
python3.12 -I run.py --check --bounds-only
```
