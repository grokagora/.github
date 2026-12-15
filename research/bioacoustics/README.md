# Which whale sounds reach a reviewer?

**First Signal · 15 December 2026 · Exploratory study of archived recordings**

A reviewer can listen to only a fraction of a recording. Which five-second clips should they hear? In Antarctic blue and fin whale recordings, a model that could also hear five seconds on either side selected **4,877 more clips with a marked sound**. Yet it missed **3,650 more individual annotations**. Several selected clips can cover the same long sound.

[Explore the duration threshold](https://grokagora.com/research/#bioacoustics) · [Data, sources and checks](DATA.md)

## The measure changes the answer

We ranked 1,273,277 clips across seven Antarctic sites. For each test we held out an entire site and trained on 120,000 clips from the other six. Each model selected the top 10% per deployment and month, rounded up. Both queues held 127,382 clips. We compared the same queues under different scoring rules.

| What counts as a match? | Clip alone | With adjacent clips | Change |
| --- | ---: | ---: | ---: |
| Selected clips containing a mark | 38,313 | 43,190 | +4,877 |
| Annotations reached for any positive duration | 32,531 | 28,881 | −3,650 |
| Annotations covered for at least half their eligible duration | 27,502 | 25,418 | −2,084 |
| Annotations covered for their entire eligible duration | 11,188 | 16,547 | +5,359 |

Of 76,195 annotations, 67,018 overlapped reviewable audio. The first minute of each recording supplied history. We counted only the part of each annotation within eligible clips. An annotation can span several clips and a clip can contain several annotations. The latter three rows credit each annotation at most once.

![Change in the number of annotations reached as the required share of each sound increases](extent.png)

The model with adjacent clips reached fewer annotations at **all seven sites**, and covered more in full at **all seven**. Among whole percentages, it first led at [61%](annotation-extent.csv). Moving the clip boundaries by 2.5 seconds moved that point to [62%](offset-annotation-extent.csv). Neither threshold tells us how much a listener needs to hear. The model also requires later audio, so we evaluated it retrospectively.

## Can a local reference help?

Instead of using both neighbors, we gave a model the current clip’s sound features and the difference between those features and their median over the preceding minute. In Antarctica this reached **33,294** annotations, 763 more than the clip alone. It gained on this measure at six sites. The change in full coverage was much smaller at +46. See the [uncertainty analysis](uncertainty.csv).

We then trained on Antarctic audio alone and applied the models to five recordings from one location off California. Each queue included 33,545 clips at 10% review per recording. The archive contains 2,947 labeled fin whale notes.

| Model input | Any overlap | At least half | Full marked interval |
| --- | ---: | ---: | ---: |
| Clip alone | 1,084 | 995 | 548 |
| Clip and difference from the preceding minute | 1,429 | 1,340 | 747 |

The local difference reached **345 more marks** at the same workload. Subtracting a more distant reference reached 1,172. Providing the preceding median separately reached 908. The advantage over clip-only scoring held across [five training seeds and three review budgets](pacific-seed-controls.csv).

The California archive has selective labels, including fixed-duration windows. We can measure retrieval of those marks. We cannot estimate how many unmarked calls were present, how many whales were present or how often a listener would identify the sound. In a separate test restricted to an approximation of the annotated sections, coverage of sequences fell from 14 to 12 of 86 at 10% review. That restriction changes both the available history and the queue.

## A separate test in Cape Cod Bay

We also ranked North Atlantic right whale alert candidates. We excluded one of 17 dates because all 7,279 records on that date had zero in the whole-seconds field. After refitting, we tested eight dates in 2009 using 39,180 review slots split across the dates.

Adding 30 minutes of alert history retained 33,709 confirmed rows, up from 33,570. But it missed **487 of 2,199** first confirmed timestamps after a gap, up from **194**. A gap here means more than 60 seconds between confirmed timestamps on the same day. The archive cannot establish acoustic silence or an animal’s arrival. [Daily counts](cape/daily.csv) · [Both year splits](cape/summary.csv) · [Timestamp audit](cape/timestamps.csv)

## Check the evidence

Run `python3 -I research/bioacoustics/verify.py` from the repository root to check the published aggregates offline. [DATA.md](DATA.md) describes the source archives, definitions and scope of the checks. The public tables support arithmetic checks. Recreating the rankings requires the recordings and model fits.

The Antarctic folds share training data, and the California test covers one location. The next test is a blinded listening comparison on recordings from a new site, with a fixed review budget and a rule for how much of a sound a listener must hear.
