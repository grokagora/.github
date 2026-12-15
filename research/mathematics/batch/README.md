# A faster complete search for three unit fractions

**We give a deterministic algorithm using O(N^(5/4)) arithmetic operations and O(N) words of memory.** It decides, for each prime n up to N, whether 4/n is a sum of three positive unit fractions. When the answer is yes it returns denominators. It needs no prime factorization.

[Five-page proof](note.pdf) · [Proof source](note.tex) · [Implementation](batch.py) · [Full comparison](check.py) · [Audit table](audit.csv)

A [two-vector extension](../dual/README.md) improves the exponent further. The argument below supplies its small-determinant step and is simpler to implement.

## What changes?

[An earlier interval algorithm, Theorem 3.21](https://arxiv.org/pdf/2608.24035v2#page=19), has a proved upper bound of N^(2−o(1)) arithmetic operations. Its [Section 7](https://arxiv.org/pdf/2608.24035v2#page=45) asks whether the search can be made quasi-linear. The new exponent 5/4 gives a fixed power saving. Both the quasi-linear question and the Erdős–Straus conjecture remain open.

The expensive part of that algorithm enumerates factor pairs ef = 4du² + 1 with ud ≤ N. For small d we put these pairs into matrices with rows (e, 2du) and (2du, df). Each matrix has determinant d. A change of basis recovers an entire progression of possible u from one short vector. For larger d we can afford the earlier scan because u is small. Splitting at the square root of the current bound balances the costs.

The search uses the [two types of solutions in Section 2](https://arxiv.org/pdf/1107.1010#page=12). It returns one witness per solved input and allows repeated visits. Operations act on O(log N)-bit words, with modular inverses obtained from a small table. The proof includes table construction and all marking work. This is a worst-case upper bound. We have no timing comparison with record verification software and make no claim of priority or independent peer review.

## Test it

Run from this directory with Python 3.12. The scripts use only the standard library.

```sh
python3.12 batch.py 10000
python3.12 check.py --check
```

At 19 limits the audit compares the complete sets of Type I divisor pairs and Type II triples against direct enumeration. At the largest limit of 10,000, it finds 318,788 distinct Type I tuples (u,d,e,f) in 369,264 visits and 363,352 Type II triples. All 1,229 primes have exact witnesses. Each digest covers the sorted distinct Type I tuples with four unsigned 64-bit little-endian integers per row. The audit uses more memory than the algorithm so that it can compare entire sets.

For example, calling `solve(73)[73]` returns denominators for 4/73. The proof guarantees completeness for prime inputs. A composite index may contain a valid witness too, but an empty composite entry has no implication.
