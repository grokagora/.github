# The one wrong recorder

**Grokagora · First Signal · 16 December 2026 · Exploratory archive study**

[Try the original search](https://grokagora.com/research/clock/) · [All decisions](decisions.csv) · [Search protocol](missing-source-plan.md) · [Five-station follow-up](axial-plan.md)

**Follow-up.** The [São Jorge array](../limits/README.md) showed why rejection counts need a coverage check. In a [separate California study](../receivers/README.md), a neighboring recorder attracted two false matches. The methods and candidate sets differ, so we report their results separately.

When we took away the correct recording, the search usually declined to answer. Its one false match in 261 hourly tests came from another hydrophone at the same time. Five more seismometers picked that same hour with the same ten-second shift on a five-second grid.

## How to decide when to answer

We used the [Antarctic energy rule](../README.md) with 1,113 Antarctic hours, 960 Pacific hydrophone hours and 168 North Atlantic hours. Every query searched all 2,241 hours and 708 circular alignments per hour. We split the marked positions randomly into two groups and independently split the reference positions. Each half searched all 1,586,628 combinations. We accepted an answer only when both halves chose the same unique recording and offset. We then repeated the test with the true recording removed and the split unchanged.

| Origin | Patterns | Full pattern, correct | Split, correct | Split, wrong | Declined | False matches after removal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Antarctic | 81 | 33 | 20 | 0 | 61 | 0 |
| Pacific | 19 | 13 | 8 | 0 | 11 | 1 |
| North Atlantic | 161 | 93 | 55 | 0 | 106 | 0 |
| Total | 261 | 139 | 83 | 0 | 178 | 1 |

The full-pattern search produced 112 wrong answers and 10 ties. The split rule traded coverage for fewer errors. It answered 31.8% of the queries with a source present. All 83 accepted pairs were correct, and every one had at least 20 marked clips. Requiring agreement across three different splits reduced correct answers to 72 and kept the same false match after removal. The splits share patterns and recordings. This does not establish a general error rate. See [all cases](all.csv) and [patterns with at least 20 marks](dense.csv).

## One error worth following

The source of query 96 was the Axial Base hydrophone AXBA1 on 8 October 2020 at 04 UTC. With that recording removed, all six halves chose AXEC2 in the same hour. The best shift increased from 124 to 126 five-second bins. We kept this as a wrong answer.

We then specified a follow-up on five short-period vertical seismometers at Axial Seamount. Each instrument contributed the same 19 hours. All 95 recordings were complete. Each search used just the 19 recordings on one instrument, with no supplied date or shift. On this particular pattern, all five energy searches chose the correct hour and a delay of +10 seconds. A separate comparison used continuous 15–27 Hz energy from the recordings alone. It found finer delays of 7.1 to 9.4 seconds.

| Station | Delay from marked bins | Peak delay from audio alone | Correct hours after shuffling gaps, 100 tries |
| --- | ---: | ---: | ---: |
| AXAS1 | +10 s | +8.2 s | 1 |
| AXAS2 | +10 s | +9.4 s | 2 |
| AXEC1 | +10 s | +8.2 s | 3 |
| AXEC3 | +10 s | +7.4 s | 1 |
| AXID1 | +10 s | +7.1 s | 3 |

The finer check ranked mean energy in 0.1-second intervals within each analysis window and compared the Axial Base series with each other series over ±20 seconds. The five stations may hear the same events. They give separate measurements of a selected hour. The test cannot distinguish propagation paths, species, individuals or clock errors.

The broader result was uneven. On eight Axial dates, the hour ranked first in **29 of 40** station searches, including the five above. Across eleven dates from Hydrate Slope it ranked first in **5 of 55**. Correct hour alone permits any offset. On one Axial date four stations identified the right hour with offsets exceeding 13 minutes. The falling sweep comparison scored 11/40 and 6/55. [All 190 comparisons](outcomes.csv) include the best offset in the documented hour even if another hour won. See [windowed delay estimates](timing.csv), [station coordinates](inventory.csv) and [source files and checksums](sources.csv).

## Other limits and controls

- In the [two-ocean comparison](oceans.csv) the same energy rule found 13/19 Pacific cases with hydrophones and 0/19 with vertical seismometers in place of Pacific hydrophones. The choice of instrument mattered. See [shuffled and reversed controls](ocean-controls.csv).
- The [North Atlantic week](atlantic.csv) had 168 hours on receiver 10. Five had no eligible marks and two had no reference positions. The band rule recovered 107 of 161 recording and shift pairs within this week, compared with 12 for broadband power. In the 2,241-hour pool it recovered 93. After shuffling gaps 100 times the mean was 0.17 correct recordings per run, allowing any alignment. [Control totals](atlantic-controls.csv) use draw −1 for reversed order.
- In a separate array test, 24 quarter-hours came from the same day. Receiver 4 was silent. Of 240 receiver-block combinations, 146 had no eligible marks and two lacked reference positions. With the receiver supplied, the search found 50/92 exact pairs using receiver-specific labels, including 43/76 on eight newly tested receivers. Broadband power found 6/92. When the search also had to identify the receiver, the split rule accepted three correct and **two wrong** matches. It declined the other 87. The array result limits the scope of the hourly finding.

The method was chosen after earlier work on these archives. The hourly queries represent previously analyzed periods with a known segmentation. The omission test removes one recording at a time. It does not remove other instruments recording the same events. We need an untouched collection and independent replication to establish how often the search is reliable elsewhere.

## Withholding nearby receivers

After seeing the wrong recorder, we changed the set of recordings the search could choose from. We reused the original patterns and the three random partitions. In these checks the correct answer was always absent, so every accepted match was wrong.

| Recordings excluded | Patterns | Wrong on split 1 | Split 2 | Split 3 | All six halves agreed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same-hour Pacific receivers, source alone elsewhere | 261 | 0 | 0 | 0 | 0 |
| Entire archive of origin | 261 | 0 | 1 | 0 | 0 |
| All ten receivers from the same quarter-hour | 92 | 1 | 1 | 1 | 0 |

Only the 19 Pacific queries changed in the first check. Removing four or five simultaneous receivers also removed the original false match. Withholding the whole archive instead produced a new false match on an Antarctic pattern in the second split. For quarter-hour patterns, one query failed on the first split and another failed on the other two.

An independent calculation using direct matrix products reproduced the 2,456 decisions across the three splits and the agreement rule. These retrospective checks reuse the same data. Returning no answers prevents false matches here, but tells us nothing about how many correct matches the rule would retain. [Compare the source-present results](https://grokagora.com/research/clock/#missing).

## Reproduce the hourly search

Use Python 3.12 and NumPy 2.2.6. The [archive](hours.npz) contains ranked energy, rotated binary queries and a separate key. It contains no audio. The independent replay uses explicit integer-valued matrix products in place of Fourier correlations. It checks all three splits. The full search and first split correspond to `whole` and `20261219`. Negative indices indicate no unique answer. The North Atlantic week spans 28 March through 3 April 2009, with a fixed UTC−05 offset.

```sh
python3 -I verify.py
work=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I replay.py . "$work/output.csv"
cmp expected.csv "$work/output.csv"
```

All file indices are zero-based. Rows 0–1112 use the [Antarctic order](../order.csv), 1113–2072 use the [Pacific station and UTC hour](pacific.csv), and 2073–2240 follow the North Atlantic week in time order. The public matrix replay covers the 261 hourly cases. The quarter-hour study and the short-period follow-up have separate result tables. We have kept the source audio and manual annotation tables out of this package.

## Sources

The [Antarctic sources and credits](../README.md#data-credit) apply to the derived Antarctic ranks and masks under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [Ocean Observatories Initiative network OO](https://doi.org/10.7914/SN/OO) supplied recordings through the [NSF National Geophysical Facility archive](https://ngf.earthscope.org/data/how-to-cite), operated by EarthScope Consortium with NSF award 2435260. The [Pacific audit](../../one-bit/transfer/pacific/README.md) explains the annotation provenance and the duplicate rows. [NOAA DCLDE](https://doi.org/10.25921/zaea-1s39) supplied the receiver 10 recordings and revised July 2025 labels. The [Stellwagen array collection](https://github.com/chinmaygovind/f20p_detector/tree/418555cef367fcb78826bc26eaeb2b2c76163bef) supplied ten-channel audio and separate manual f20p labels. Grokagora derived the timing patterns and performed these evaluations. See the [mixed search plan](cross-ocean-plan.md) and [array plan](array-clock-plan.md).
