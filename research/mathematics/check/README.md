# Independent replay of the polynomial sieve

The [main calculation](../advance/run.py) combines filters using the Chinese remainder theorem and removes whole sets of residues at a time. This [second implementation](direct.py) allocates one byte for each k with 0 ≤ k < G/24 and marks forbidden indices directly in n = 24k+1. It enumerates all ordered factorizations for (14a), solves the two congruences in (15b) and (15d) by substitution and uses SymPy for factorization and modular square roots.

**All 33 sets of surviving residues matched exactly by count and SHA-256 digest.** This includes all 24 contenders for the seven-prime optimum, the smaller baselines, and the three [eight-prime finalists](../extension/README.md). The digest covers all survivors in increasing order as unsigned little-endian 64-bit integers. Both programs use the same seven mathematical families. A shared error in their derivation could survive this check.

Run `uv run --python 3.12 --with sympy==1.14.0 python -I direct.py` from this directory. The largest period uses more than one billion bytes before the factor caches. Allow several minutes. The [first 32 hashes](../advance/results.csv) and [last hash](../extension/README.md#the-finite-verification) are used only for the final comparison in each run.
