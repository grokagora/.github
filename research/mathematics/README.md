# How many formulas cover the same fractions?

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
