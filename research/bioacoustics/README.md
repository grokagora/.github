# Which whale sounds reach a reviewer?

**First Signal · 15 December 2026 · Updated 16 December 2026 · Exploratory study**

[**When a search declines to answer**](clock/limits/README.md) · On eight dates in the Azores, the search found the exact recording and shift once in 120 attempts. It declined the other 119. In a separate [California test](clock/receivers/README.md), two searches chose a neighboring instrument after the original recording was removed.

[**Which calls reach the review queue?**](upcalls/README.md) · At 2,890 review slots, two-stage ranking matched 1,387 right whale calls, compared with 1,344 for the original hybrid. The replay would send 5,780 of 36,992 candidates to Perch. Total savings across deployments remain unknown.

[**What if the recording is missing?**](clock/transfer/README.md) We searched 2,241 hours of audio from three oceans using the timing of fin whale calls. Requiring two halves of each pattern to agree gave **83 exact matches**, 178 declines and no wrong answers. When we removed the correct recording for each query, one false match survived. Five more seismometers picked the same hour and ten-second shift on a five-second grid. [Withholding simultaneous receivers](./clock/transfer/README.md#withholding-nearby-receivers) removed that false match, but withholding an entire archive produced another on one of three splits.

**[The missing hour](clock/README.md)** · Given 1,113 Antarctic recordings, the search recovered the recording and simulated clock shift for **33 of 81** patterns of marked fin whale calls. Every pattern had a known match. [Try every pattern](https://grokagora.com/research/clock/).

**[Which recorder heard the call?](one-bit/transfer/pacific/README.md)** · Two Pacific annotation files shared 2,358 entries. A falling sweep picked the documented station on all 19 selected dates from four or five candidates. Only two stations supplied marks. [Compare the errors on shorter windows](https://grokagora.com/research/one-bit/#pacific).

**[Which way did the pulse play?](one-bit/transfer/playback.md)** · A rule comparing 500 bits with their reverse chose chronological order on 81.48% of 78,760 marked clips, against 51.21% of all eligible clips. Randomizing phase reduced the marked score to 49.98%. [Reversing the source samples](one-bit/transfer/pacific/boundary-results.md) required a separate check on two groups.

**[A month at sea, one bit at a time](one-bit/README.md)** · At 10% review per hour in the Azores, the 4.41 MB index reached 3,260 marks against 3,317 for the strongest waveform method. On [Antarctic recordings](one-bit/transfer/README.md), none of the six evaluable sites retained both 90% of the strongest waveform count and 90% of its gain over chance. [Score the month](https://grokagora.com/research/one-bit/) or [compare sites](https://grokagora.com/research/one-bit/#transfer).

**[Whale calls in reverse](backwards/README.md)** · Reversing the sound in every five-second clip from the Azores lost 1,501 matches and added 1,379 others. The total changed by only 122. [Compare regions and listening budgets](https://grokagora.com/research/backwards/) or [replay the test](backwards/replay.py).

A reviewer can listen to only a fraction of a recording. Which five-second clips should they hear? In Antarctic blue and fin whale recordings, a model that could also hear five seconds on either side selected **4,877 more clips with a marked sound**. Yet it missed **3,650 more individual annotations**. Several selected clips can cover the same long sound.

[Explore the duration threshold](https://grokagora.com/research/#bioacoustics) · [California transfer](#california-transfer) · [Review windows](#review-windows) · [Casey Station](#casey-station) · [Dates reached](#which-recordings-reach-the-reviewer) · [Data, sources and checks](DATA.md)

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

In a separate comparison, we gave a boosted tree model the current clip’s sound features and the difference between those features and their median over the preceding minute. In Antarctica this reached **33,294** annotations, 763 more than the clip alone. It gained on this measure at six sites. The change in full coverage was much smaller at +46. See the [uncertainty analysis](uncertainty.csv).

## California transfer

**16 December 2026.** When each model could choose clips anywhere in a recording, the same feature helped boosted trees and hurt logistic regression. We trained both classifiers on the same samples of Antarctic audio. We then ranked five recordings from [one location off California](https://doi.org/10.5281/zenodo.4661495). Each model received the same 33,545 review slots at 10% per file.

For each classifier we compared the clip alone with the clip plus its difference from the preceding minute’s median. We counted how many of 2,947 marked fin whale notes overlapped the selected audio for any positive duration. Each row represents one sample of 120,000 training clips. The arrows show the counts before and after adding the difference.

| Training seed | Boosted trees | Change | Logistic regression | Change |
| --- | ---: | ---: | ---: | ---: |
| 20261215 | 1,084 → 1,429 | +345 | 1,174 → 1,028 | −146 |
| 20261216 | 1,037 → 1,504 | +467 | 1,173 → 1,085 | −88 |
| 20261217 | 1,120 → 1,408 | +288 | 1,184 → 1,086 | −98 |
| 20261218 | 1,170 → 1,519 | +349 | 1,200 → 1,079 | −121 |
| 20261219 | 1,019 → 1,299 | +280 | 1,110 → 1,000 | −110 |

With the clip alone, logistic regression reached **30–136 more marks** than boosted trees. With the local difference, boosted trees led by **299–440**. These ranges compare the models within each training sample.

We set the criterion for the logistic test before fitting it, after seeing the tree results. We required an increase in pooled retrieval at 10% review in every sample. **All five samples fell short.** The same reversal held at 5% and 20% review, and when we required at least half the marked duration. For complete coverage at 10%, logistic regression gained in two samples, tied in one and lost in two. At the individual file level it reached more marks by any overlap in 4 of 25 comparisons, tied once and lost 20 times.

An independent implementation reproduced the 30 logistic review queues and all 180 result rows. The training samples can overlap and the test recordings recur throughout. This checks sensitivity to model choice on data we had already studied. A new recording site is still needed to test generalization.

[Explore all three review budgets](https://grokagora.com/research/#california) · [Boosted tree counts](pacific-seed-controls.csv) · [Logistic regression counts](pacific-linear.csv) · [How to check the comparison](DATA.md#comparing-classifiers)

### Reference controls and limits

For the first boosted tree fit at 10%, the local difference raised half coverage from 995 to 1,340 and complete coverage from 548 to 747. With a more distant reference the model reached 1,172 marks by any overlap. Providing the preceding median separately reached 908. The local difference reached 1,429. The result depends on how the model uses that information.

The California archive has selective labels, including fixed-duration windows. We can measure retrieval of those marks. We cannot estimate how many unmarked calls were present, how many whales were present or how often a listener would identify the sound. In a separate test restricted to an approximation of the annotated sections, coverage of sequences fell from 14 to 12 of 86 at 10% review. That restriction changes both the available history and the queue.

## Review windows

The model comparison changed when we gave each ten minutes an equal share of listening time. Logistic regression went from reaching **88–146 fewer marks** with the local difference to **32–52 more**. Boosted trees gained **94–127** under the ten-minute rule. These gains compare each model with its own clip-only baseline under the same rule.

We kept the same scores and the same 33,545 five-second review slots. Instead of taking the highest scores anywhere in each file, we chose 12 clips from every 120 eligible clips and rounded up the quota for the final partial window. We specified the test before scoring these queues. We expected the models to respond in opposite directions in every training sample. That prediction failed in all five.

### Marks reached out of 2,947 at 10% review

| Seed | Logistic, file | Logistic, ten minutes | Trees, file | Trees, ten minutes |
| --- | ---: | ---: | ---: | ---: |
| 20261215 | 1,174 → 1,028 | 1,010 → 1,042 | 1,084 → 1,429 | 1,030 → 1,134 |
| 20261216 | 1,173 → 1,085 | 1,005 → 1,048 | 1,037 → 1,504 | 1,039 → 1,166 |
| 20261217 | 1,184 → 1,086 | 1,024 → 1,076 | 1,120 → 1,408 | 1,056 → 1,152 |
| 20261218 | 1,200 → 1,079 | 1,017 → 1,058 | 1,170 → 1,519 | 1,058 → 1,152 |
| 20261219 | 1,110 → 1,000 | 984 → 1,018 | 1,019 → 1,299 | 988 → 1,112 |

Each arrow goes from the clip alone to the same clip plus its feature difference from the preceding minute’s median. Under ten-minute quotas, clip-only logistic counts fell by 126–183 compared with file-wide review. Logistic counts with the added feature changed by −37 to +18. Boosted trees with the feature lost 187–367 marks. The best observed counts here came from the augmented trees under file-wide review.

### What changed within the recordings?

We [swapped the number of slots](DATA.md#separating-allocation-from-ordering) the two rankings gave each ten-minute window. For logistic regression, adopting the local reference’s allocation reduced retrieval under either ranking in every sample. Reordering the clips while keeping the original clip-only allocation changed the count by −7 to +25. Which windows received the slots accounted for most of the file-wide loss.

The pooled gains hide exceptions. With ten-minute quotas at 10%, logistic regression lost marks in four of 25 individual recording and training sample pairs. At 20%, it lost nine marks in one pooled comparison. A second implementation refitted the models and reproduced all 360 queues and 2,160 aggregate rows from the same prepared features. The recordings come from one selectively labeled site. The checks cannot establish whether a listener would recognize a call.

[Compare both policies](https://grokagora.com/research/#california) · [Review window counts](pacific-windows.csv) · [Methods and checks](DATA.md#review-windows)

## Casey Station

**16 December 2026 · Test on new recordings.** We fixed the comparisons and saved the rankings before opening the [Casey annotations](https://doi.org/10.26179/31rv-ft61). We trained on 120,000 clips from six Antarctic locations, excluding all years from Casey. We then ranked 130,641 eligible five-second clips from 187 files recorded near the station in 2018–19.

We asked whether adding the difference from the preceding minute’s median would help both models under ten-minute quotas. **Both gained in both observers’ records.** We also tested the full California pattern, which required a loss for logistic regression when ranking across each recording. **That prediction failed.** Both models gained under whole-recording review too.

### Marks reached with 13,121 review slots

Each arrow compares the clip alone with the clip plus its difference from the preceding minute. Each queue used 10% of eligible clips, rounded up per recording. A mark counts once if any part of it fell in selected audio. The observers marked the same archive separately. We kept their counts separate.

| Observer | Eligible marks | Review window | Logistic regression | Boosted trees |
| --- | ---: | --- | ---: | ---: |
| A | 517 | Ten minutes | 125 → 146 | 118 → 131 |
| A | 517 | Whole recording | 144 → 186 | 163 → 174 |
| B | 2,176 | Ten minutes | 382 → 447 | 338 → 399 |
| B | 2,176 | Whole recording | 414 → 507 | 386 → 458 |

The choice of review window had a consistent effect. At fixed model, input, observer and budget, whole-recording review reached **19–60 more marks** than ten-minute quotas in all 24 comparisons across 5%, 10% and 20%. These comparisons reuse the same recordings. They are descriptive and correlated.

### Which days account for the difference?

Observer A had eligible marks on ten dates, observer B on 45. On one date alone A marked 191 of 517 sounds. We kept the queues fixed and removed each marked date in turn from the count. The ten-minute gains remained positive in all four comparisons. The smallest remaining gain was two marks. For whole-recording review, one omission reduced the gain for trees on A’s marks from 11 to zero.

Pooling the two fin whale pulse categories also hides losses. Under ten-minute quotas at 10%, trees reached 65 of B’s 264 `Bp.20Plus` marks with the clip alone and 63 with the reference. The pooled count rose by 61. Both the choice of metric and the distribution of marks matter.

A separate implementation reproduced all 36 queues and 216 aggregate rows from the same prepared features. This test used one training sample and one station. Casey files are shorter than the California recordings, and the annotation procedures differ. Unmarked clips cannot establish absence or false alarm rates. The comparison measures access to archived marks. It does not measure recognition by a listener.

[Compare Casey with California](https://grokagora.com/research/#casey) · [Counts by observer and category](casey.csv) · [Date sensitivity](casey-sensitivity.csv) · [Method and checks](DATA.md#casey-station)

## Which recordings reach the reviewer?

**16 December 2026 · Exploratory follow-up.** In one Casey comparison, ranking a whole recording instead of reserving time in each ten-minute window brought **60 more annotations** into the review queue. Yet the reviewer would encounter marked sounds from **two fewer dates**. The change dropped three dates and added one.

We saw this example in observer B’s annotations with logistic regression using the preceding minute as a reference. Each queue selected 13,121 five-second clips from the same archive of 187 recordings. Each sampled date has one recording. The results count a mark if selected audio overlaps it for any positive duration.

| Where we assigned the 10% budget | Marks out of 2,176 | Dates out of 45 | Earliest marks out of 45 |
| --- | ---: | ---: | ---: |
| Every ten minutes | 447 | 34 | 15 |
| Each recording | 507 | 32 | 13 |
| Each month | 677 | 30 | 14 |

### How often did the trade-off occur?

After seeing the total mark counts, we set two tests for the saved queues. Would whole-recording review preserve the number of dates with at least one mark reached in every comparison? Would it preserve the number of dates where we reached the earliest eligible mark? Both tests failed. At 10% there are eight comparisons, pairing two models, two inputs and two observers. The columns count how many comparisons improved, tied or declined when we moved from ten-minute quotas to whole recordings.

| Outcome | Improved | Tied | Declined |
| --- | ---: | ---: | ---: |
| Marks reached | 8 | 0 | 0 |
| Dates reached | 0 | 6 | 2 |
| Earliest marks reached | 3 | 3 | 2 |

Three of the six ties in date counts hid a change in which dates the reviewer would hear. Only one comparison lost both dates and earliest marks. Across all three budgets, whole-recording review reached more marks in all 24 comparisons and fewer dates in six.

We also grouped marks within a recording using gaps between annotations. At 10% review and a 30-second gap, whole-recording review reached fewer groups in all eight comparisons. Changing the gap to 60 seconds reduced that count to three. At five minutes it fell to two. The gaps describe the annotations. They cannot establish acoustic silence, separate animals or the start of a biological event.

### What would random selection reach?

We calculated the exact average for a random draw without replacement under each queue’s original quotas. Across three review rules, three budgets, two classifiers, two inputs and two observers, **all 72 comparisons exceeded the random average for marks reached**. In 25 the ranking reached fewer dates than that average. Observer A accounted for 24 of those 25 cases and had marks on just ten dates. The two observers used the same recordings. These comparisons are correlated, and a difference from the mean is not a significance test.

### A fixed reservation did not solve the problem

We tried reserving half of each recording’s original quota, rounded up, then filling the remaining slots from the highest scores that month. We fixed the rule after studying the original queues. At 10% we required more marks than whole-recording review with no loss of dates or earliest marks. **Four of eight comparisons passed.** Seven gained marks, one lost a date and three lost earliest marks. Compared with unrestricted monthly ranking, the reservation cost 19–79 marks in all eight comparisons.

A second implementation reproduced the original and reserved queues, the coverage counts and the random expectations to the precision shown. This work reuses one site and a single training sample. It cannot establish how many calls were present or which a listener would recognize.

[Compare the queues](https://grokagora.com/research/#casey-dates) · [Coverage](casey-breadth.csv) · [Date exchanges](casey-exchanges.csv) · [Random averages](casey-random.csv) · [Reservation results](casey-reserve.csv) · [Definitions and checks](DATA.md#recording-dates-and-first-marks)

## A separate test in Cape Cod Bay

We also ranked North Atlantic right whale alert candidates. We excluded one of 17 dates because all 7,279 records on that date had zero in the whole-seconds field. After refitting, we tested eight dates in 2009 using 39,180 review slots split across the dates.

Adding 30 minutes of alert history retained 33,709 confirmed rows, up from 33,570. But it missed **487 of 2,199** first confirmed timestamps after a gap, up from **194**. A gap here means more than 60 seconds between confirmed timestamps on the same day. The archive cannot establish acoustic silence or an animal’s arrival. [Daily counts](cape/daily.csv) · [Both year splits](cape/summary.csv) · [Timestamp audit](cape/timestamps.csv)

## Check the evidence

Run `python3 -I research/bioacoustics/verify.py` from the repository root to check the published aggregates offline. [DATA.md](DATA.md) describes the source archives, definitions and scope of the checks. The clock experiment includes the derived ranks needed to repeat the search. Recreating the classifier rankings requires the recordings and model fits.

The Antarctic folds share training data, and the California test covers one location. The next test is a blinded listening comparison on recordings from a new site, with a fixed review budget and a rule for how much of a sound a listener must hear.
