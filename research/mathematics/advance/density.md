# Exact effect of the printed coprimality conditions

Fix h ≥ 1 and take odd primes Q coprime to h. Set p = Qt+b with hb ≡ −1 mod Q. Among those Q admitting the identity in [the divisor theorem](../divisors/note.tex), let δ(h) be the limiting proportion that also admit a presentation satisfying **all five** gcd conditions printed below (15d) in [Proposition 3 of the 2014 preprint](https://arxiv.org/pdf/1406.6307#page=6). Gcds are taken in ℤ[t]. In both numerator and denominator count primes Q ≤ x, then let x tend to infinity with h fixed.

The exact retained fraction is

```text
4 ∤ h     δ(h) = φ(h)/h

4 ∣ h     δ(h) = product of f(ℓ,e) over prime powers ℓ^e exactly dividing h/4

          f(ℓ,e) = ℓ^(−floor(e/2))                      for e odd
                 = ℓ^(−e/2) + 1 − 1/ℓ                   for e even.
```

The empty product is 1. In particular δ(2) = 1/2 and **δ(4ℓ³) = 1/ℓ for every prime ℓ**. The fraction missed by the printed restriction can approach one. This statement concerns the printed proposition. It makes no assumption that a computational implementation enforced that restriction.

## Reduction to two integer gcds

Discard the finitely many primes below or equal to the exceptional bound in the [theorem](../divisors/note.tex). The only possible row is (14a), with m = 4BCD−1 = Q and w = (hB−C)/Q either 0 or C. Given such a triple, the two conditions

```text
gcd(B,C) = gcd(C,D) = 1
```

are necessary and sufficient for all five. In fact A = (B+pC)/Q has integer coefficients and slope C, so gcd(A,B) = 1. Since Q ≡ −1 mod C, the identity QA = B+pC gives C dividing A+B. Hence E = (A+B)/C is monic linear. Any common factor of E and A divides B = CE−A, so monicity makes it a unit. Monicity also gives gcd(E,4BD) = 1. Finally F = Q is coprime to 4BCD = Q+1.

## When 4 does not divide h

Here w = 0, so C = hB. Coprimality forces B = 1, C = h and D = (Q+1)/(4h). The soluble primes satisfy Q ≡ −1 mod 4h. Of their h reduced classes Q ≡ 4hj−1 mod 4h², exactly φ(h) satisfy gcd(j,h) = 1. The [prime number theorem in arithmetic progressions](https://bpb-us-w2.wpmucdn.com/faculty.umaine.edu/dist/1/19/files/2022/08/analyticnumbertheory.pdf#page=85) gives each class equal relative frequency.

## When 4 divides h

Write N = h/4. It suffices to consider w = C, so

```text
C²D = N,     B = (Q+1)/(4CD).
```

Indeed any w = 0 option requires 4h dividing Q+1 and already has an admissible w = C alternative using C = 1, D = N, B = (Q+1)/h.

By the theorem, soluble primes satisfy Q ≡ −1 mod L where L = 4 times the product of ℓ^ceil(e/2) over the exact prime powers ℓ^e in N. For each such power put u = vℓ((Q+1)/4) and c = vℓ(C). Thus u ≥ ceil(e/2). Since vℓ(D) = e−2c, coprimality of C and D permits precisely the following choices.

- If c = 0, integrality of B requires u ≥ e.
- If c > 0, then e is even and c = e/2. Coprimality of B and C requires u = e/2.

These local choices combine by multiplying the specified prime powers for C. No other prime divides C. For primes already in the class −1 mod L, the excess u−ceil(e/2) is at least j with limiting frequency ℓ^(−j) for each fixed j ≥ 0. Indeed the stronger condition gives the single class −1 mod Lℓʲ, and φ(Lℓʲ) = ℓʲφ(L) since ℓ divides L. The same argument for a product of distinct prime powers shows that the local tests are independent in the limit. The two disjoint choices have respective frequencies ℓ^(−floor(e/2)) and, only for even e, 1−1/ℓ. Multiplication proves the formula.

## All residue classes at one prime slope

Now allow all nonzero residues b modulo a prime Q = 4k−1. Write S(Q) for the soluble residues and T(Q) for those retained by the printed gcd conditions. Each b corresponds to exactly one h mod Q by hb ≡ −1 mod Q. By the odd-slope reduction and [row 14a](README.md), the soluble b are exactly

```text
−B/C ≡ −u/k mod Q,   where BCD = k and u = B²D runs over the divisors of k².
```

The two-gcd reduction above still applies. It used only m = Q.

**At least one class is lost exactly when k is divisible by a prime square.** If k is squarefree every factorization BCD = k is pairwise coprime. Conversely suppose ℓ² divides k for a prime ℓ. Use h = ℓ and b ≡ −1/ℓ mod Q. Here Q ≥ 4ℓ²−1 exceeds both exceptional bounds in the divisor theorem. Since 4 does not divide ℓ, only w = 0 is possible. The class is soluble by B = 1, C = ℓ, D = k/ℓ. These are the only choices with gcd(B,C) = 1 and they violate gcd(C,D) = 1. Distinct repeated prime factors give distinct lost residues.

### Fraction of slopes affected

Among primes Q ≡ 3 mod 4, the limiting fraction losing at least one class is **1 − 3A/2 ≈ 43.9066%**, where A is [Artin’s constant](https://mathworld.wolfram.com/ArtinsConstant.html). This uses only its Euler product. The denominator here counts prime slopes, giving each slope equal weight.

For any finite set of primes ℓ, the conditions ℓ² dividing k have independent limiting frequencies. Indeed each requires Q ≡ −1 mod 4ℓ². Relative to Q ≡ 3 mod 4 the frequency is 1/4 at ℓ = 2 and 1/(ℓ(ℓ−1)) at odd ℓ, by prime equidistribution and the Chinese remainder theorem. The limiting product for avoiding all prime squares is therefore

```text
(3/4) × product over odd primes ℓ of (1 − 1/(ℓ(ℓ−1))) = 3A/2.
```

To justify the infinite product, count Q ≤ x. For primes y < ℓ ≤ x^(1/4) with y ≥ 2, the [Brun–Titchmarsh inequality, Theorem 1.1](https://ora.ox.ac.uk/objects/uuid%3Af34a2af4-c36d-4f9b-bad7-016a7a989203/files/m22685a8edf2e5142a452f7a8fd0f6ea3#page=2) bounds the count in each class −1 mod 4ℓ² by O(x/(ℓ² log x)), uniformly for large x. Summing gives O(x/(y log x)). For larger ℓ count all multiples of ℓ² among k ≤ (x+1)/4. Their total is O(x^(3/4)). Divide by the number of primes Q ≡ 3 mod 4 up to x, asymptotic to x/(2 log x), then let x tend to infinity followed by y.

### How many classes can one slope lose?

**For every ε > 0 there is a positive-density progression of primes Q at which fewer than ε of all soluble classes survive the restriction.** The divisors u ≤ k of k² give distinct residues because k < Q. This accounts for at least half the divisors. For ℓ^e exactly dividing k, the two gcd conditions allow e+2 assignments of its powers to B,C,D. Either C takes all e or C takes none and B takes any exponent from 0 to e. Hence

```text
|S(Q)| ≥ (1 + product of (2e+1))/2,
|T(Q)| ≤ product of (e+2),
|T(Q)|/|S(Q)| ≤ 2 × product of (e+2)/(2e+1).
```

Each factor in the last product is at most 1, and at most 4/5 for e ≥ 2. Choose r with 2(4/5)^r < ε and fix distinct primes ℓ₁,…,ℓᵣ. Every prime Q ≡ −1 modulo 4(ℓ₁⋯ℓᵣ)² satisfies the bound. This reduced progression has positive relative density among primes.

## Finite check

Run `python3.12 -I run.py --check` in this directory. The [program](run.py) enumerates B,C,D and compares both integer gcd tests with the fixed-h criterion above. It checks all 727,329 pairs with 1 ≤ h ≤ 256, Q an odd prime below 32,768 coprime to h and Q above the exceptional bound.

The program separately tests all residue classes for all 1,765 primes Q ≡ 3 mod 4 below 32,768. Exactly 772 lose at least one class. For example, at Q = 21,599 the printed restriction retains 96 of the 221 soluble classes. The limits follow from the proofs above.
