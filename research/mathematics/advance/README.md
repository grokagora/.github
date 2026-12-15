# Choosing the seven primes in the Erdős–Straus sieve

The [eight-prime extension](../extension/README.md) now compares every eight-prime choice and proves the unique optimum for that size. The original seven-prime calculation follows.

**The first seven primes after 3 uniquely maximize the mean gap in this sieve. Extending them by 29 beats extending them by 31.** These address two predictions in [§4.1 of the 2014 preprint](https://arxiv.org/pdf/1406.6307#page=11) for prime factors. The paper predicted the first result and the opposite ordering for the two extensions. The calculation below proves a statement about one class of polynomial identities. The Erdős–Straus conjecture remains open.

| Primes added to 5, 7, 11, 13, 17, 19 | Period | Unresolved classes | Mean gap |
| --- | ---: | ---: | ---: |
| 23 | 892,371,480 | 147,348 | 6,056.22 |
| 23, 29 | 25,878,772,920 | 2,101,514 | 12,314.35 |
| 23, 31 | 27,663,515,880 | 2,256,591 | 12,258.99 |

The first row reproduces the 2014 count. The second reproduces the [2025 verification paper, §2](https://arxiv.org/pdf/2509.00128#page=2). For the comparison, cross multiplication gives `29 × 2256591 − 31 × 2101514 = 294205 > 0`. We make no claim of an optimum over all eight-prime choices, arbitrary composite factors, running time, or priority.

## Precise statement

Take a set S of distinct primes above 3. Put G = 24 times their product. Consider residues r between 1 and G with r ≡ 1 mod 24 and gcd(r,G) = 1. Call a residue covered if, for p = Gt + r, the identity

```text
4/p = 1/X + 1/Y + 1/Z
```

holds in rational functions with X,Y,Z in ℤ[t] of positive leading coefficient. A solution with fewer terms can be padded using 1/X = 1/(2X) + 1/(2X). Every construction here has positive values for t ≥ 0. We require one formula on the whole progression. Allowing a different formula on every subclass of a finer progression would change the problem.

Write R(S) for the set of uncovered residues. The mean gap G/|R(S)| measures how densely the surviving classes recur among integers. A survivor can still have many numerical decompositions. Our theorem is that among **all** sets S of size seven, the unique maximizer is {5,7,11,13,17,19,23}.

The sieve first skips nonunits since prime inputs larger than every member of S cannot occur there. The nonunits for the finite comparison below have formulas by scaling. Indeed 4/5 = 1/2 + 1/4 + 1/20 and 4/7 = 1/2 + 1/28 + 1/28. Every prime from 11 through 83 is a unit modulo 840 outside the [six classical exceptions](../README.md).

## Why an infinite optimization is finite

An invertible square residue can never be covered. This is the [square obstruction, Proposition 2](https://arxiv.org/pdf/1406.6307#page=4), proved again below. The Chinese remainder theorem gives exactly

```text
H(S) = product of (q−1)/2 over q in S
```

such residues, since a unit square is 1 mod 24 and there are (q−1)/2 unit squares mod q. Thus

```text
G/|R(S)| ≤ G/H(S) = 24 × product of 2q/(q−1).
```

Every factor on the right decreases with q. If the largest of seven primes is at least 89, even using the smallest six other primes gives at most 2,615,977/432, strictly below 892,371,480/147,348. Testing the same rational inequality on all seven-element subsets of the primes from 5 through 83 leaves **24 sets**, including the proposed winner. [The exact counts](results.csv) put each of the 23 rivals strictly below it. The comparison uses integer arithmetic throughout. No assumption on primes beyond 83 is needed.

## Why the enumeration is exhaustive

The seven congruences are classical. See [Proposition 1.9 in the earlier classification](https://arxiv.org/pdf/1107.1010#page=8) and [equations (14a)–(15d) in the 2014 paper](https://arxiv.org/pdf/1406.6307#page=6). We derive the precise integer-coefficient version to make explicit which coprimality conditions enter the calculation.

### Reduction in ℤ[t]

Since r and G are coprime, p is irreducible in the unique factorization domain ℤ[t]. It divides at least one of X,Y,Z by cross multiplication. If it divided all three, cancellation would give 4 as a sum of three reciprocals of eventually positive integer values, impossible. Write the denominators as pᵢ xᵢ, ordering them so (p₁,p₂,p₃) is (p,p,1) or (1,1,p).

Remove the common gcd D of the xᵢ. Let A,B,C be the pairwise gcds of the remaining factors, respectively omitting the first, second and third. Choose positive leading coefficients. These gcds are pairwise coprime. Write

```text
x₁ = DBCu,   x₂ = DCAv,   x₃ = DABw.
```

The factors u,v,w are pairwise coprime and respectively coprime to A,B,C. Cross multiplication yields

```text
4DABCuvw = p₃Avw + p₃Buw + p₂Cuv.
```

Consequently u and v divide p₃, while w divides p₂. Whenever that divisor is p, the corresponding original denominator was chosen coprime to p. Thus u = v = w = 1. This gives two possibilities.

| Case | Equation | Denominators |
| --- | --- | --- |
| 14 | 4ABCD = A+B+pC | pBCD, pACD, ABD |
| 15 | 4ABCD = p(A+B)+C | BCD, ACD, pABD |

In case 15, p does not divide C because p does not divide the first denominator. Thus in both cases C divides A+B. Set E = (A+B)/C and arrange deg A ≥ deg B.

In case 14, 4ABD = p+E. If deg ABD exceeded 1 then deg E = deg ABD, forcing B,C,D constant by CE = A+B. But (4BCD−1)A = B+pC would make A linear. Therefore deg ABD = 1. Either D is linear with A,B,C constant, or A is linear with B,D constant and C constant or linear.

In case 15, 4ABD = 1+pE, so deg B + deg C + deg D = 1. Put F = 4BCD−p. Then FA = pB+C and FE = 4B²D+1. If B is linear, D is constant and the last right side has no real root. Since F has degree at most one, it must be constant. If B is constant and A nonconstant then FA = pB+C again forces F constant. The remaining case has A,B,C constant and D linear.

### Recovering the congruences

The table gives all choices of positive integer constants and all conditions on r. Each listed period must divide G. A congruence with negative powers uses a multiplicative inverse. Quantities absent from the choices are reconstructed below. The variables k and a are local to each row.

| Row | Choices | Conditions on r | Period |
| --- | --- | --- | --- |
| 14a | k = BCD, a = 4k−1, q divides k² | r ≡ −q/k mod a | a |
| 14b | k = AB, E divides A+B | r ≡ −E mod 4k | 4k |
| 15a | k = AB, E divides A+B | r ≡ −1/E mod 4k | 4k |
| 15c | k = BD, F divides 4Bk+1 | r ≡ −F mod 4k | 4k |
| 14c | k = BD, a = E | r ≡ −a−4Bk mod 4ka | 4ka |
| 15b | k = BC, a = F | r ≡ −a mod 4k, r ≡ −C/B mod a | 4ka |
| 15d | k = CD, a = F | r ≡ −a mod 4k, r² ≡ −4Ck mod a | 4ka |

- In 14a, A = (B+pC)/a. Since C is coprime to a, the period a must divide G. Here q = B²D gives q/k = B/C. Conversely reduce q/k to B/C and set D = k/(BC). This is integral since at each prime the absolute difference between its exponents in q and k is at most its exponent in k.
- In 14b and 15a put C = (A+B)/E. The respective formulas for D are (p+E)/(4k) and (pE+1)/(4k). In 15a the constant term forces E coprime to 4k.
- In 15c, C = (p+F)/(4k) and A = (pB+C)/F. The stated divisor condition gives integrality because 4k(pB+C) = (4Bk+1)p+F and F is coprime to 4k.
- In 14c, A = (p+a)/(4k) and C = (p+a+4Bk)/(4ka).
- In 15b put D = (p+a)/(4k). In 15d put B = (p+a)/(4k). Both use A = (pB+C)/a. First 4k divides G and a is coprime to 4k since r is a unit. In 15b, divisibility of pB+C by a requires a to divide GB, hence G. In 15d, 4k(pB+C) = p²+ap+4Ck. Divisibility as polynomials requires a to divide G² and 2rG, hence G because a is odd and gcd(r,G) = 1. Conversely the stated residue tests and 4ka dividing G give integrality.

Each reconstruction satisfies its equation by substitution. In the last three rows a is odd and coprime to 4k. In 14c this follows from 4ka dividing G, since G/4 is squarefree and the residue test forces a odd. Each of the last three rows with a = 1 would require r ≡ 3 mod 4 and may be skipped.

### The square obstruction

If r is a unit square mod G, there are arbitrarily large t for which p is a square. Choose such a t with all auxiliary quantities positive. In case 14 put U = D, s = p. In case 15 put U = DE, s = pE². Substituting A = CE−B gives in either case

```text
s = (4BCU−1)E − 4B²U.
```

Write L = 4BCU−1. Since s is a square coprime to L, the Jacobi symbol (s/L) must be +1. Yet (s/L) = (−U/L) = −1. Indeed L ≡ 3 mod 4, for every odd prime q dividing U reciprocity gives (q/L) = (−1/q)(L/q) = 1 since L ≡ −1 mod q, and if U is even then L ≡ 7 mod 8. This contradiction proves the bound.

## A coprimality check that changes the answer

An extra gcd(C,D) = 1 appears in the line after (15d) in the 2014 preprint. The pairwise gcds in the reduction are A,B,C. They impose no general requirement that C and D be coprime. Enforcing this extra condition in row 14a alone, with B/C in lowest terms, raises the count at 120,120 from 192 to 194. The two lost residues are **2,641 and 36,961**.

For either residue take A = (2p+9)/143, B = 9, C = D = 2. The identity

```text
4/p = 1/(36p) + 1/(4Ap) + 1/(18A)
```

holds on the entire progression since 143 divides 120,120 and 2r+9. The reported counts agree with the derivation that omits the extra condition. This discrepancy concerns the printed condition. It gives no reason to reject the paper’s numerical verification. See also the [infinite family of examples](../divisors/note.tex) and the [exact fraction excluded among solvable prime slopes](density.md).

## Reproduce the calculation

Run with Python 3.12 and the standard library from this directory. The check takes about half a minute on the development machine.

```sh
python3.12 -I run.py --check
```

[The enumeration](run.py) groups a congruence of period L by d = lcm(L,24)/24. Thus d divides the product of the selected primes. In row 14a, L is d or 3d, whichever is 3 mod 4. In every other row, L = 4hd with h in {1,2,3,6}. Keep residues compatible with 1 mod 24. When adjoining prime q, group the new congruences of support dq by residue mod d, recording the forbidden residues mod q as bits. The Chinese remainder theorem combines each previously surviving class with precisely its allowed nonzero residues mod q.

Integer factorization uses trial division and Pollard rho for splitting, with deterministic primality tests on the first twelve prime bases. The program refuses inputs at or above 2⁶⁸ in the primality test, below the [first strong pseudoprime for these bases, Theorem 1.1](https://arxiv.org/pdf/1509.00864#page=2). The largest value needed is 191,317,527,710,753,043,601. All counts and inequalities are exact.

Each SHA-256 digest in [results.csv](results.csv) covers the sorted surviving residues in [1,G), each encoded as an unsigned eight-byte little-endian integer. A [separate implementation](../check/direct.py) crosses out arithmetic progressions directly. The check also compares the full list at 120,120 to [the earlier computation](../extensions.csv), verifies the two-residue discrepancy, and reproduces all seven reported prefix counts.
