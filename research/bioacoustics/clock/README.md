# The missing hour

**Grokagora · First Signal · 16 December 2026 · Exploratory archive study**

[Try all 81 searches](https://grokagora.com/research/clock/) · [Rebuild the inputs](REBUILD.md) · [Inspect every result](replay.csv) · [Pacific station audit](../one-bit/transfer/pacific/README.md)

**Later field tests.** On [eight dates in the Azores](limits/README.md), requiring two halves of a pattern to agree yielded one exact answer and 119 declines. In [California and two forests](receivers/README.md), we tested whether a neighboring recorder or overlapping audio could explain a match when the source was absent. [Compare the outcomes](https://grokagora.com/research/clock/#receivers).

A list of whale call times can lose its recording name and its starting time. Can we recover both from the gaps between calls?

We took 81 human annotation lists from Antarctic recordings, removed their identifiers and shifted each list by an unknown number of five-second intervals. Searching 1,113 recordings at every possible circular shift recovered **33 of 81 recording and shift pairs exactly**. All 33 wins were unique. Ten of the 48 misses had a tie for first. The most useful clue was the order of the gaps.

**[What if the right recording is missing?](transfer/README.md)** We expanded the search to 2,241 hours, removed the source of each pattern and followed the one false match to five more stations.

## Where the search worked

| Marked five-second clips | Queries | Recording and shift correct |
| --- | ---: | ---: |
| 1 to 4 | 23 | 0 |
| 5 to 19 | 14 | 2 |
| 20 or more | 44 | 31 |
| All | 81 | 33 |

We kept one hour from each distinct file with at least an hour of complete audio. The first minute was ineligible. A query contains a mark for each of the remaining 708 clips containing at least one midpoint of a manually annotated fin whale pulse. Multiple midpoints in one clip count once. We retained all 5,125 marked clips across 81 nonempty patterns, including nine with a single mark.

| Deployment | Candidate files | Queries | Exact hits | Exact hits among queries with ≥20 marks |
| --- | ---: | ---: | ---: | ---: |
| Balleny Islands 2015 | 168 | 17 | 9 | 9/12 |
| Casey 2014 | 191 | 4 | 0 | — |
| Kerguelen 2005 | 200 | 15 | 6 | 6/9 |
| Kerguelen 2014 | 199 | 25 | 11 | 11/15 |
| Kerguelen 2015 | 196 | 20 | 7 | 5/8 |
| Ross Sea 2014 | 159 | 0 | — | — |

The 44 denser cases came from two locations. Location, signal quality and number of marks vary together. Ross Sea contributes competing recordings but no positive test. Unmarked clips can contain calls.

## Does the order matter?

We measured every successive gap, including the gap across the end of the recording. We shuffled the order of these gaps separately for each pattern and repeated the search 100 times. The control got credit for finding the correct recording **at any shift**. The original patterns found 33 recordings under this rule as well.

| Correct recordings in a shuffled run | Runs |
| ---: | ---: |
| 0 | 59 |
| 1 | 40 |
| 2 | 1 |

The mean was **0.42 recordings per run** and the central 95% of observed totals lay between zero and one. All shuffled hits came from the 44 denser patterns. Seventeen sparse patterns cannot change under gap reordering up to rotation. In 1,396 of 8,100 permutations the ordered gap vector stayed identical, including none of the 4,400 dense permutations. The shuffle tests sensitivity to ordering. It also disrupts local clusters, so it cannot isolate a biological rhythm or establish a significance level for a population.

## Search and controls

We removed each clip's mean, resampled from 250 to 100 Hz, and applied a symmetric 15–27 Hz filter. We scaled each five-minute block by its mean absolute amplitude, excluding the first and last ten samples of each filtered clip from the scale estimate. We ranked eligible clips within each recording by mean squared amplitude after scaling.

At every circular alignment, the score is the mean rank at marked positions minus the mean rank at unmarked positions that have no marked neighbor. The biggest difference wins. Integer arithmetic compares the differences under a common denominator. A tie splits credit equally. The browser shows the first maximizing pair and the tie count. Adjacent shifts overlap heavily. The 788,004 possible matches for each query are correlated.

With alignment supplied, a falling sweep found 32 recordings, a one-bit queue found 42 and band energy ranks found 49 under the matched rule. We chose the energy statistic **after seeing these results** and fixed it for the joint test. An exploratory standardization by each recording's spread over shifts reached 36/81. See the [aligned comparisons](summary.csv), [joint results](clock-summary.csv) and [query ranks](clock.csv). The single gap permutation in the joint table used seed 20261216 before the repeated, rotated replay.

Every query has a known partner and a fixed recording boundary. The experiment simulates a circular offset within the eligible 59 minutes. It cannot determine whether a partner is absent, measure clock drift, recover arbitrary splices or identify a whale. These archives informed earlier experiments. Independent implementations agreed on the results from these data. Generalization to fresh recordings remains open.

## Reproduce the result

Run from this directory. The first check uses only the Python standard library. The second runs the full search, including the 100 shuffles. Use Python 3.12 with NumPy 2.2.6 and SciPy 1.18.1 for a byte comparison. See the [rebuild guide](REBUILD.md) for a separate implementation beginning with the source audio and annotation files.

```sh
python3 -I verify.py
work=$(mktemp -d)
python3 -I gap_replay.py --output "$work/replay.csv" --draws 100 --workers 4
cmp replay.csv "$work/replay.csv"
```

- [ranks.bin](ranks.bin) holds 1,113 rows of 708 little-endian unsigned 16-bit integers. Each value is twice the one-based midrank minus one. [patterns.txt](patterns.txt) contains 81 rotated binary masks. Only these two inputs enter the search.
- [answers.csv](answers.csv) lists the correct row and forward offset for each mask. All file indices and offsets start at zero. The web display numbers recordings and queries from one. [order.csv](order.csv) maps rows to the [source catalogue](candidates.csv). The nonzero offsets and recording permutation use seed 20261217.
- [replay.csv](replay.csv) uses draw −1 for the original patterns. Draws 0 through 99 use seeds 20261218 through 20261317. The last field records an identical ordered gap vector. The exact column is empty for shuffled patterns because their original alignment no longer applies.

## Data credit

The [Australian Antarctic Data Centre IWC-SORP library](https://doi.org/10.26179/5e6056035c01b), [original study](https://doi.org/10.1038/s41598-020-78995-8) and [BioDCASE development release](https://doi.org/10.5281/zenodo.18832958) credit the recording and annotation teams. We used the [bp20 and bp20plus call classes](https://biodcase.github.io/challenge2026/task2#call-description). Grokagora derived the ranks, shifted patterns and evaluation tables from these sources under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This experiment is outside the official challenge evaluation.
