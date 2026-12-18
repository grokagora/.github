# How many formulas cover the same fractions?

Other results · [Parity in quantum state conversion](quantum/README.md), [two exact square tiling minima](records/README.md) and [a proposed no-three-in-line improvement](lines/README.md).

**A period that halves the remaining density.** Two programs independently recover all 31,620,848 remaining classes at [period 802,241,960,520](period/README.md). Every smaller positive period in this polynomial sieve has a smaller mean gap. The calculation does not raise the verification limit for the conjecture.

**A faster interval search.** The [two-vector algorithm](dual/README.md) ([proof PDF](dual/note.pdf)) gives an arithmetic upper bound of O(N^(6/5) log^(3/5)(2N)) for finding a three-term decomposition or certifying its absence for each prime up to N. The algorithm avoids prime factorization. The [simpler one-vector proof](batch/note.pdf) gives O(N^(5/4)) and explains the change of basis.

**Eight primes.** We [proved the unique optimum](extension/README.md) among all sets of eight distinct primes above 3 in the polynomial sieve, and showed why an optimum can be computed for any fixed number of primes.

**Follow-up results.** A [divisor test for odd progressions](divisors/README.md) gives counterexamples to a printed coprimality condition. We also [proved the seven-prime optimum](advance/README.md) for a polynomial sieve and tested the two suggested extensions. Adding 29 beats adding 31.

The [Erdős–Straus conjecture](https://arxiv.org/abs/1107.1010) asks whether every integer `n ≥ 2` admits positive integers `x, y, z` with `4/n = 1/x + 1/y + 1/z`. We tested a finite question. Within the family below, what is the smallest set of formulas covering every residue class the full family can reach?

**Eight formulas suffice modulo 840, and eight are necessary within this family.** They cover 186 of the 192 classes coprime to 840. The six misses are 1, 121, 169, 289, 361 and 529, exactly the squares of invertible residues in the [classical reduction](https://doi.org/10.1017/S1446788712000468).

## Extending the modulus

We multiplied 840 by each of the next six primes after 7. The baseline applies only the classical modulo 840 test to the same coprime classes in each row. A miss means the test supplied no formula. It says nothing about whether a decomposition exists.

| Modulus | Coprime classes | Baseline misses | Search misses | Minimum formulas |
| ---: | ---: | ---: | ---: | ---: |
| 840 | 192 | 6 | 6 | 8 |
| 9,240 | 1,920 | 60 | 36 | 13 |
| 10,920 | 2,304 | 72 | 50 | 13 |
| 14,280 | 3,072 | 96 | 72 | 20 |
| 15,960 | 3,456 | 108 | 74 | 20 |
| 19,320 | 4,224 | 132 | 78 | 17 |
| 24,360 | 5,376 | 168 | 146 | 13 |

At 9,240 the search resolves 24 of 60 baseline misses. For instance, 1,129 is 289 modulo 840. The formula `(11, 1, 1, 1)` gives the exact identity

```text
4/1129 = 1/285 + 1/29354 + 1/8365890
```

These counts weight each coprime class equally. They measure neither the frequency of primes nor a record for the conjecture. This is an exploratory comparison with no claim of novelty.

## What makes a formula valid?

For modulus `M`, enumerate positive `a, b, c` with odd `a`, `4ab` dividing `M` and `c` dividing `b`. Choose `e` in {0, 1, 2}. Each tuple defines

```text
x = (n + a)/4
d = n^e b c
y = (nx + d)/a
z = nxy/d
```

A tuple covers a coprime residue when `4b` divides `n + a` and `a` divides `nx + d`. Adding `M` to `n` preserves both tests because `M/4` is a multiple of both `a` and `b`.

The tests make `x` and `y` positive integers with `b` dividing `x`. Hence `d` divides `(nx)²`. Each tested modulus has squarefree odd part, so `a` is coprime to `b` and therefore to `d`. Since `a nxy = (nx)² + nxd`, this makes `z` integral too. Finally `1/y + 1/z = a/(nx) = 4/n − 1/x`.

## Check the minimum

Each row in [certificates.csv](certificates.csv) gives a selected formula and a residue it covers. For each modulus, take the union of the selected formulas and compare it with the union of all permitted tuples. They agree. For a lower bound, check every permitted tuple against the witness column for that modulus. Each covers at most one witness. Covering all witnesses therefore needs at least as many formulas as the table reports.

[The search](run.py) greedily covers the most remaining classes and separately selects incompatible witnesses, starting with the fewest options. Greedy selection alone gives no guarantee. The program fails if the bounds differ. It also checks the fraction identity by integer multiplication one full period beyond every selected match.

Run from this directory with Python 3.12 and the standard library. Omit `--check` to regenerate the certificates.

```sh
python3.12 -I run.py --check
```

## A second search on the 36 misses

**Two of the 36 classes have formulas outside our first family.** We recover the cases 1,201 and 6,001 in [equations 7 and 8 of a 2011 paper](https://www.csm.ro/reviste/Revue_Mathematique/pdfs/2011/1/Ionascu.pdf#page=6). At modulus 120,120 our calculation reproduces the count in [section 4.1 of a 2014 preprint](https://arxiv.org/pdf/1406.6307#page=11). This is a replication. The minimum of 13 above applies only to the initial family.

| Modulus | Classes to revisit | Newly covered | Unresolved | Square classes among unresolved |
| ---: | ---: | ---: | ---: | ---: |
| 9,240 | 36 | 2 | 34 | 30 |
| 120,120 | 432 | 240 | 192 | 180 |

The second row starts again from all 36 original misses. Each has 13 representatives modulo 120,120. Exactly one is divisible by 13, leaving 12 coprime representatives. The 240 include the 24 representatives of 1,201 and 6,001. All classes already covered modulo 9,240 inherit their formulas. This gives coverage of 22,848 of 23,040 coprime classes modulo 120,120.

The twelve remaining nonsquare classes are 3,361, 12,601, 20,521, 30,241, 57,961, 77,281, 79,081, 85,201, 88,321, 90,721, 112,561 and 113,401. Being missed by a family of identities says nothing about a particular integer failing the conjecture.

### How to read an extended certificate

[The extended table](extensions.csv) gives a formula for each new match and labels every miss as a modular square or an open nonsquare. The same command above checks both tables.

Write the remainder after the first fraction as `4/n − 1/x = a/s`. For any positive divisor `d` of `s²`, take

```text
y = (s + d)/a
z = (s + s²/d)/a
```

If both are integral then `1/y + 1/z = a/s` by cancellation. The two modes in the file give different ways to choose the first denominator.

- **shift** chooses `x = (n + a)/4`, `s = nx`, `h = x/b` and `d = n^e h^j q`. We require `4b` to divide both the period and `n + a`, and `q` to divide `b²`.
- **scale** chooses `x = bn`, `a = 4b − 1`, `s = bn` and `d = q`. We require `a` to divide the period and `bn + q`, with `q` dividing `b²`.

The shift search first retries the original tuples at the new period. It then tries three more tests. For `(e,j) = (2,0)` require `a | 4q + 1`. For `(1,1)` require `a | b + q`. In either case `a` can now lie outside the factors of the modulus. For `(0,1)` require `a | bn + q` and `4ab | M`. These conditions make `a` divide `s + d` for the whole progression. Multiplying the two numerators by `4q` in the first case or `q` in the other two verifies the complementary divisibility directly. These multipliers are coprime to `a` because `a` is odd, `q` divides `b²` and any common prime of `a` and `b` would divide both `n` and the modulus.

As a direct certificate check, the script tests all three positive denominators and the cross-multiplied identity at seven consecutive period indices starting at zero. Each denominator is a rational polynomial in the period index of degree at most two. Integral values at the first three indices imply integral finite differences, hence integrality at every integer index. The formulas stay positive for positive inputs. The cross-multiplied difference has degree at most six, so seven exact zeros suffice.
