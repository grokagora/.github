# The best eight primes for the polynomial sieve

**The unique optimum among all eight distinct primes above 3 is 5, 7, 11, 13, 17, 19, 23 and 29.** This is a computer-assisted theorem about the mean gap in one Erdős–Straus sieve. It extends the [seven-prime result](../advance/README.md) to an optimization over infinitely many choices that the square bound alone fails to settle.

The [2014 preprint, §4.1](https://arxiv.org/pdf/1406.6307#page=11) proposed using 31 as the eighth prime. The [2025 verification paper, §2](https://arxiv.org/pdf/2509.00128#page=2) used 29 and reported the winning count. Our contribution here is to rule out every alternative eight-prime set. We make no claim of priority. The result gives no new numerical verification limit for the conjecture, which remains open.

| Primes added to 5, 7, 11, 13, 17, 19 | Period | Unresolved classes | Mean gap |
| --- | ---: | ---: | ---: |
| 23, 29 | 25,878,772,920 | 2,101,514 | 12,314.35 |
| 23, 31 | 27,663,515,880 | 2,256,591 | 12,258.99 |
| 29, 31 | 34,880,085,240 | 2,947,221 | 11,834.91 |

These are the three cases that required a full count. We do not rank the other sets against one another.

## What is optimized?

For a set S of primes above 3 let G = 24 times their product. Consider r in [1,G) with r ≡ 1 mod 24 and gcd(r,G) = 1. A class is covered if 4/(Gt+r) is a sum of three reciprocals of polynomials in ℤ[t] with positive leading coefficients, identically in t. Write R(S) for the remaining classes and g(S) = G/|R(S)|. Larger g means fewer classes per integer to check. It measures neither runtime nor the difficulty of any individual denominator.

We use the [derivation of the seven congruences and the square obstruction](../advance/README.md). Every unit square survives. By the Chinese remainder theorem there are H(S) = ∏ (p−1)/2 such classes, with the factor (p−1)/2 taken once per p in S. Hence g(S) ≤ G/H(S).

## Reducing to 29 sets of seven primes

Write the eight primes in ascending order, with prefix P of length seven and final prime q. Set M = ∏ P, H = H(P) and T = 25,878,772,920 / 2,101,514. The square bound for matching or beating T is

```text
48 M q ≥ T H (q−1).
```

Its upper bound for g decreases with each prime. If the seventh prime is at least 73, even using the smallest six possible primes and replacing both last primes by 73 gives an upper bound below 12,310. Enumerating all seven-element subsets of the primes from 5 through 71 now suffices. For each prefix, test the next available prime and discard the prefix if it already fails.

[The resulting table](results.csv) contains 29 prefixes. For 26 of them, T H > 48 M, so q ≤ floor(T H / (T H−48 M)). The largest such cap is 1,815. For the other three prefixes **every** larger q passes the square bound. Their first six primes are the smallest possible and their seventh is 23, 29 or 31.

## Bounding those three infinite tails

Take the H classes that are unit squares on the prefix. Each has q−1 lifts to the enlarged period. Every old congruence misses all of these lifts. For a new congruence of period L, write lcm(L,24)/24 = dq with d dividing M. A single compatible residue class at this support excludes at most

```text
W(d) = H / H(primes dividing d)
```

lifts, since it fixes one value modulo q and one value at each prime dividing d. Summing these weights over congruences gives an upper bound on the loss, even with overlaps. If this bound is U, then |R(P ∪ {q})| ≥ (q−1) H − U.

### A reciprocity restriction

Suppose n belongs to one of these lifts, 4D divides 24M, and n ≡ −a mod 4D with a positive. Then a ≡ 3 mod 4 and the Jacobi symbol (−D/a) equals −1. Indeed, for each odd prime ℓ dividing D we have (a/ℓ) = (−1/ℓ), so reciprocity gives (ℓ/a) = 1. If D is even then a ≡ 7 mod 8, giving (2/a) = 1 as well.

Three exclusions follow, using the [congruence table](../advance/README.md).

- In (15c), if q divides B then 4D divides 24M. Taking a = F, the condition F dividing 4B²D+1 would make −D a unit square modulo a, impossible.
- In (14c), if q divides B then 4D divides 24M and so does a = E. Now n ≡ −4B²D mod a, while n is a unit square modulo a. This gives the same contradiction.
- In (15d), unless q divides D we can take a = F and use n² ≡ −4C²D mod a to obtain the contradiction.

In particular, the potentially quadratic term in q from (15c) disappears on these lifts.

### Counting the possible hits

Use τ(x) for the number of positive divisors of x. For an odd number x, at most half its divisors are 3 mod 4. The number of divisors that are 1 mod 4 minus the number that are 3 mod 4 factors into nonnegative sums of alternating signs or of ones.

Fix d dividing M. In (14a) the period a is dq or 3dq, whichever is 3 mod 4. Write k = (a+1)/4. There are at most τ(k²) hits and k is coprime to d.

In all other rows the period has the form 4gq with g = hd, h in {1,2,3,6}. For each h the hit bounds are as follows.

- In (14b) and (15a), assign q to the first factor of AB = gq by symmetry. For each B dividing g, let x be the odd part of B + (g/B)q. Both rows require E ≡ 3 mod 4. Together they give at most τ(x) hits, and x is coprime to 2g.
- In (15c) only q dividing D remains. Each B dividing g gives at most τ(4Bgq+1)/2 hits since F ≡ 3 mod 4. The argument of τ is coprime to 2g.
- In (14c), (15b) and (15d), remove q from the product ka = gq in the notation of the table. Let a₀ be the remaining odd part of a after removing q if present. For each odd a₀ dividing g there are τ(g/a₀) ways to split the other factor in two. In (14c) there are two possible locations for q, in (15b) three, and in (15d) one. The quadratic condition in (15d) has at most τ(a₀) roots since a₀ is odd and squarefree. The combined bound is therefore

```text
sum over odd a₀ | g of τ(g/a₀) (5 + τ(a₀))
    = 2^[2 divides g] (5 × 3^s + 4^s)
```

where s counts the odd primes dividing g. The equality follows by individually assigning each odd prime to a₀ or its complement. The two programs evaluate opposite sides of this equality.

### Explicit constants for every q ≥ 100,000

For x coprime to E, positive j,r, set

```text
C(E,j,r) = ceiling of the product over primes p < (j+1)^r not dividing E
           of max over e ≥ 0 of (je+1)^r / p^e.

τ(x^j)^r ≤ C(E,j,r) x.
```

This follows prime by prime. Consecutive ratios of the maximized expression decrease, and at p ≥ (j+1)^r the maximum is 1. We use (j,r) = (2,3) for (14a), (1,5) elsewhere. The [Python check](run.py) enumerates exponents with rational arithmetic. The [C++ sieve](sieve.cpp) stops when the next ratio falls to one or below.

Put Q₀ = 100,000. In the bounds above replace k by ceil((3dQ₀+1)/4), the odd part x by B + (g/B)Q₀, and 4Bgq+1 by 4BgQ₀+1. Use E = d for k and E = 2g otherwise. Round the resulting roots up and round halves up. Multiply each hit bound by W(d) and sum. Call the result U₀.

For q ≥ Q₀ every argument of the divisor bound is at most its substituted upper bound times q/Q₀. Before integer rounding the real-valued bounds grow by at most that factor, since the exponents 1/3 and 1/5 are below one. Thus the actual number of lost lifts is at most U₀ q/Q₀ for all such primes. Rounding is needed only at Q₀. Consequently

```text
g(P ∪ {q}) ≤ 24 M Q₀ / ((Q₀−1) H − U₀).
```

| Seventh prime | H | U₀ | Upper bound on mean gap, rounded up |
| ---: | ---: | ---: | ---: |
| 23 | 142,560 | 6,342,320,816 | 11,276.52 |
| 29 | 181,440 | 7,834,085,353 | 10,913.61 |
| 31 | 194,400 | 8,318,080,955 | 10,814.53 |

All three bounds are strictly below T. This step controls arbitrarily large prime factors without estimating how frequently they occur.

## The finite verification

Of the remaining 29,340 sets, 29,337 have a certified upper bound on g strictly below T. [The table](results.csv) records the first decisive test for each set, grouped by prefix.

| Test | Sets ruled out | Calculation |
| --- | ---: | --- |
| Coarse | 25,529 | Replace universal divisor bounds by partial factorizations where tighter. |
| Partial | 3,031 | Test known divisors for compatibility with the square prefix, charging every unknown divisor. |
| Weighted | 267 | Fully factor the relevant integers and sum the weights of compatible hits. |
| Union | 510 | Combine overlapping hits by bit masks at each square prefix. |
| Full | 3 sets counted exactly | Restore all congruences and all unit residues. |

For a partial factorization, after removing prime factors below p, the remaining integer y has at most floor(log y / log p) prime factors with multiplicity. Call this integer b. The code counts by repeated division. Thus τ(y^j) ≤ (j+1)^b. When testing known divisors, the powers 1,y,…,y^j are included for y > 1. The unused allowance covers all remaining divisors even if every one gives a hit. For the paired rows (14b) and (15a), each unknown divisor is charged twice.

The union calculation groups hits modulo dq by residue modulo d. A bit at position x means the lift congruent to x mod q is covered. For each square prefix, take the union of matching bit masks and count the distinct exclusions. An unvisited square prefix can lose at most (q−1)/2 lifts by the original square obstruction. This permits early termination once a strict comparison is proved.

For the three full counts the program starts at period 24 and successively adjoins each prime. It keeps all surviving residues, restores the cases excluded only on square prefixes, and counts all distinct exclusions without early termination. The three counts agree with a [separate direct sieve](../check/direct.py). For the third row of the first table, direct marking and a separate divisor enumeration also produced the same SHA-256 digest of the sorted survivors, using the [earlier encoding](../advance/README.md).

```text
57d1b50deed589825df1edf1a7e93cd0700b7fe93644095a8a2472b3550f0482
```

### Arithmetic ranges

The finite candidates have M ≤ 114,779,665, H ≤ 453,600 and Mq ≤ 5,011,506,500,000. The largest argument 4Bgq+1 used on square prefixes is at most 36,165,884,255,340,840,000,001, below 2⁷⁵. In the three full counts the additional quadratic arguments are bounded by 144(Mq)²+1 with Mq ≤ 1,453,336,885. Products in the primality test use repeated doubling if the modulus exceeds 64 bits. Cross products in score comparisons, divisor expansions and the root bounds use unsigned 128-bit arithmetic where needed.

In a partial factorization, after removing primes below 131 the remaining number has at most 5 prime factors in (14a), 6 for the paired rows and 10 in (15c), all with multiplicity. Thus the allowance per generated divisor is at most 1,024 before doubling for the paired rows. The number of divisor searches per prefix and q is 2⁷ + 2 × 3⁹ = 39,494. The program stops if a search would generate more than 32,768 divisors. Even charging 39,494 × 453,600 × 32,768 × 1,024 × 2 gives less than 2⁶¹. These bounds apply to the stated finite comparison.

## Why an optimum is computable at every fixed size

Fix s ≥ 1 and let q be the largest of s selected primes. The total number of new residue tests on adjoining q is O(q^ε) for every fixed ε > 0, with effective constants depending only on s and ε. Indeed there are at most 2^(s−1) supports d, and each squarefree factorization in the seven rows has boundedly many assignments depending only on s. Even without the reciprocity restriction, all divisor arguments are at most 145 q^(2s), including k² in (14a) and the quadratic case in (15c). Use C(1,1,r) above with r > 2s/ε. The quadratic congruence has at most two roots per odd prime factor.

Each test can remove at most one lift per old survivor after splitting into individual roots. If the old mean gap is g, the new one is therefore between g q/(q−1) and g q/(q−1−K q^ε) for sufficiently large q and an effective K. In particular it tends uniformly to g in relative terms when ε < 1.

Start with the empty set, of gap 24. Given a maximizing set of size s−1, adjoining any new prime strictly improves its gap because the zero lift is discarded. Use that improvement as an incumbent. The uniform upper bound, with the old optimum in place of g and ε = 1/2, gives a computable threshold beyond which no q can match it. The remaining search is finite. This argument proves existence and computability. The sharper bounds above make the size-eight calculation practical.

## Reproduce

From this directory run the full check with Python 3.12 and a C++17 compiler supporting unsigned 128-bit integers. The program uses standard libraries only. The three-worker run took about two minutes on the development machine.

```sh
python3.12 -I run.py --check --jobs 3
```

The primality checks use the first twelve prime bases below 2⁷⁸, strictly below the [first simultaneous strong pseudoprime in Theorem 1.1](https://arxiv.org/pdf/1509.00864#page=2). Pollard rho supplies factors. All comparisons use integer arithmetic. The floating-point root estimate serves only to initialize an integer search.

For a short audit, the following command checks the candidate list, independently derives all three infinite-tail bounds, and validates the totals and exact comparisons in the table. It skips the finite sieve.

```sh
python3.12 -I run.py --check --bounds-only
```
