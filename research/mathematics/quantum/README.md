# When four copies beat every odd number

**For this pair of entangled states, four input copies can match four target copies more closely than any odd number of inputs can match any positive number of targets.** The four-copy score is $124917/131072$, about 0.953041. The ceiling for odd inputs is $2\sqrt{2}/3$, about 0.942809.

[Preprint](https://github.com/grokagora/quantum-conversion/blob/5af2861109d9eea7ca4401c9621d9d62f200238c/paper/quantum-conversion.pdf) · [Original exact calculation](https://github.com/grokagora/quantum-conversion/blob/5af2861109d9eea7ca4401c9621d9d62f200238c/checks/independent.py) · [Lean statements](https://github.com/grokagora/quantum-conversion/blob/5af2861109d9eea7ca4401c9621d9d62f200238c/lean/QuantumResult.lean) · [Independent finite check](check.py)

## What the score means

Two parties share $n$ copies of the source state. Each can apply a unitary transformation to all their own systems. They can add local pure states to match dimensions. They must keep every system, with no measurements, communication or shared catalyst. Discarding one input would defeat the odd-copy bound.

We compare the whole resulting state with $m$ copies of the target. The largest absolute overlap is the **root fidelity** $F(n,m)$. A score of one means a perfect match. This is a mathematical model. We ran no quantum hardware trial.

| Schmidt probability | Source count | Target count |
| --- | ---: | ---: |
| 1/4 | 0 | 1 |
| 1/8 | 6 | 0 |
| 1/16 | 0 | 12 |
| 1/32 | 8 | 0 |
| 0 | 0 | 1 |

Both states have entropy 3.5 bits and information variance 0.75 bits². The optimal overlap pairs the largest Schmidt probabilities first, padding the shorter list with zeros, and sums $\sqrt{pq}$ over the pairs.

For odd $n$, each positive source probability is a power of two with an odd exponent. Every positive target probability has an even exponent. One member of each pair must therefore be at least twice the other. This gives $\sqrt{pq}\leq\sqrt{2}(p+q)/3$. Both lists sum to one, so the bound holds for every target length.

## When does a different target length help?

The first 190 input lengths each have a unique best target length of $m=n$. At 191 inputs, 192 targets win by a small margin.

| Inputs | Targets | Root fidelity |
| ---: | ---: | ---: |
| 191 | 191 | 0.942640338 |
| 191 | 192 | 0.942654550 |

Run `python3 -IB check.py` from this directory with Python 3.9 or later. The script uses only the standard library. It enumerates the individual four-copy products, then groups equal probabilities and merges the sorted groups for all 36,672 pairs with $1\leq n\leq191$ and $1\leq m\leq2n$. Integer comparisons decide the winners. Only the displayed decimals are rounded.

Longer targets cannot win. At most $14^n$ terms contribute and each target probability is at most $4^{-m}$. By Cauchy–Schwarz, $F(n,m)^2\leq14^n/4^m<1/4$ for $m>2n$. Every row we checked has a score above 1/2.

This calculation checks the finite comparisons independently of the preprint’s prefix sums. The asymptotic results require separate proofs. Which steps AI proposed and the costs of finding, tuning and reusing the method remain unknown. The comparison establishes no computational speedup.
