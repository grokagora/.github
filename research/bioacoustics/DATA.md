# How to check the bioacoustics results

From this directory, run the following command with Python 3.11 or later.

```sh
python3 -I verify.py
```

[The verifier](verify.py) uses the standard library and resolves files relative to itself. It runs offline. It checks row keys, reconciles subtotals, recomputes the duration crossings and compares matched queues across sites, recordings, seeds and dates. It also checks the direction and size of the headline changes.

## Reproduce the follow-up studies

The same command checks the published results below. Rebuilding the inputs or repeating a full search takes additional steps.

| Study | Evidence and replay |
| --- | --- |
| [Missing sources](clock/transfer/README.md) | [Verify the counts](clock/transfer/verify.py) for 261 hourly and 92 quarter-hour patterns. [Replay the hourly search](clock/transfer/README.md) with the source available and withheld. |
| [The missing hour](clock/README.md) | [Rebuild the ranks and shifted patterns](clock/REBUILD.md) from recordings, or use the supplied inputs to [repeat the 81 searches and 100 shuffles](clock/README.md#reproduce-the-result). Every query has a known partner. |
| [Pacific station audit](one-bit/transfer/pacific/README.md) | [Rebuild the comparisons](one-bit/transfer/pacific/replay/README.md) for 58 ten-minute windows on 19 dates. [Check sensitivity to resampling](one-bit/transfer/pacific/boundary-results.md). |
| [Playback direction](one-bit/transfer/playback.md) | [Rebuild the first two groups](one-bit/transfer/playback-standalone.md) and inspect [counts for four more](one-bit/transfer/transfer-counts.csv). The six-group test reverses the encoded bits. |
| [One-bit search](one-bit/README.md) | Use the [C scorer](one-bit/score.c) or the [source replay](one-bit/replay.py). Compare [Antarctic sites](one-bit/transfer/README.md) and [October review quotas](one-bit/transfer/pooled.md). |
| [Time reversal](backwards/README.md) | [Repeat the Azores test](backwards/replay.py) and compare [paired counts across four regions](backwards/methods.md). |

## Scope of the review tables

The review tables below contain aggregate results. Reconstructing the audio features, fitting the classifiers, reranking clips and redoing the resampling would require the underlying observations and analysis code. These tables omit audio, individual annotations, analyst identifiers and model weights.

## Reading the Antarctic tables

The recordings come from 11 deployments at seven locations. Each fit held out one location across all years and sampled 120,000 eligible clips without replacement from the other six. Training data overlap across folds. The target was overlap with any mark from seven blue and fin whale sound categories.

Each recording was divided into complete, consecutive five-second clips. The first 12 supplied context only. For each deployment and recording-start month in UTC, we took the highest scoring 5%, 10% or 20% of eligible clips, rounding up. Tied scores used a common seeded ordering. Review budgets count audio clips. We have no measurements of analyst time.

We calculated 64 spectral features per clip from five one-second spectra, taking the mean and maximum of 32 frequency channels. All four models used histogram gradient boosting with 96 iterations, a learning rate of 0.07, up to 15 leaves per tree, a minimum of 32 observations per leaf and L2 regularization of 2. Early stopping was disabled.

| Method | Inputs |
| --- | --- |
| `current` | Features of the clip being ranked |
| `history` | Current and previous clips plus means over the preceding three and twelve clips |
| `symmetric` | Previous, current and next clips, repeating the current clip at the end of a recording |
| `relative` | Current features plus their differences from the corresponding medians over the preceding twelve clips |

[Original site counts](sites.csv) and [shifted site counts](offset-sites.csv) report eligible clips (`n`), marked clips (`positive`), queue length (`selected`) and marked clips retained (`retained`). A qualifying run starts with a marked clip following twelve consecutive unmarked clips. It ends at the next unmarked clip or recording boundary. The columns `first`, `first_kept` and `any_in_run` count qualifying runs, runs whose first clip was selected and runs with any clip selected. The `start_bins` column counts selected clips containing at least one annotation onset.

### Counting individual annotations

[Coverage by site and label](annotation-coverage.csv) includes subtotals. Use `site=ALL` and `label=ALL` together for totals. Summing the entire table double counts results.

* Each eligible annotation contributes at most one hit per threshold. A selected clip may touch multiple annotations. The overlap duration is the sum of all intersections with selected clips, in microseconds.
* `any_hit` requires strictly positive overlap. A boundary touch earns no credit. The `half` and `full` columns require at least half and all of the eligible duration. `eligible_us` and `heard_us` sum eligible and selected durations across marks. Overlapping marks can count the same audio twice.
* `whole` and `whole_hit` restrict eligibility and any overlap to marks entirely within the reviewable audio. The original grid has 67,018 eligible marks, 66,388 of them untruncated. `unique_rows` and `unique_hit` remove repeats with the same recording, type and boundaries. `onset_hit` counts marks whose onset fell inside a selected clip.
* `gained` and `lost` compare any overlap against the clip-only queue on the same grid at the same budget.

[Duration curves](annotation-extent.csv) supply the counts behind the [figure](extent.png). Select one budget and subset. For each integer `percent` from 0 through 100, subtract `current` from `symmetric` in the `covered` column. Zero means any positive overlap. Positive thresholds require at least that percentage of eligible duration. At 10% review on the original grid, the difference changes from −101 at 60% to +118 at 61%. This crossing describes the scoring rule. We have no listening evidence for a perceptual threshold.

[Shifted coverage](offset-annotation-coverage.csv) and [shifted curves](offset-annotation-extent.csv) repeat the fits after moving the clip boundaries forward 2.5 seconds and discarding incomplete clips. The eligible set changes. [Common intervals](offset-common-intervals.csv) restricts both phases (`phase_us`) to the same 65,539 fully observable marks.

[Site sensitivity](uncertainty.csv) reports differences from clip-only scoring at 10% review. Wins and losses exclude ties. The omission range drops each site in turn. The `low` and `high` values describe the central 95% of 10,000 paired resamples of deployment-months within each site, in percentage points. The verifier checks the site counts, omission range and point estimates. The monthly observations needed to regenerate the resampling bounds are outside this release.

## California transfer and controls

[Recording inventory](pacific-source.csv) covers five Channel Islands files at one location across four deployments. The 2,765 primary Raven marks span 2.8 seconds each. We assigned 2.6 seconds to 182 additional start times following the source methodology. The 2,947 rows retain repeated entries. The archive contains selected examples, so unmarked audio may contain additional calls.

[Clip and run counts](pacific.csv) use the Antarctic definitions, with `marked` for positive clips and `raven` for selected clips overlapping a primary mark. The budget is rounded up separately per file. The `archive` scope uses complete files. The `sections` scope keeps only clips fully inside a supplied non-note interval or an inferred song section, then restarts the one-minute warm-up after every interruption. These sections depend on the labels. The inventory's `reviewed` column counts section clips before warm-up.

* `transfer` trains on 120,000 Antarctic clips and scores California audio without local fitting or calibration.
* `refit` trains on other California deployments, holding out all files from the evaluated deployment.

[Annotation coverage](pacific-coverage.csv) uses the full-file queues. Per-file counts appear at 0%, 50% and 100% duration. The `ALL` rows include every integer threshold. The `raven` subset changes the marks used for grading while keeping the queue fixed.

[Boosted-tree controls](pacific-seed-controls.csv) repeat the comparison for training seeds 20261215 through 20261219. The first seed gives the reported reference comparison. The `median` control adds the preceding median as a separate input. The `distant` control subtracts a one-minute median from approximately half a file away, which can include later audio. The five files, five seeds and three budgets give 75 paired comparisons on reused recordings. These comparisons measure sensitivity to training samples and queue sizes.

### Comparing classifiers

The [logistic regression counts](pacific-linear.csv) use the same five Antarctic training samples as the [boosted trees](pacific-seed-controls.csv). Each seed selected 120,000 clips without replacement from 1,273,277 eligible Antarctic clips. The samples can overlap. We knew the tree results when we specified the linear test. Before fitting it, we required an increase in pooled `any` at 10% review for every seed. All five comparisons went the other way.

For each sample we fitted logistic regression on 64 clip features (`current`) and again on those features plus 64 differences from the preceding minute’s medians (`relative`). We standardized each column using the training sample’s mean and population standard deviation. The objective was summed binary log loss plus half the squared coefficient norm, with an unpenalized intercept and equal sample weights. Neither classifier used California data for fitting or calibration.

Use these steps to check the comparison.

1. Match the files by `seed`, `budget`, `recording` and `method`. The two tables have 180 matching keys. Each file has 12 warm-up clips. Multiply its remaining clip count by the review fraction and round up per file. At 10% review, rounding by file gives 33,545 slots across 335,440 eligible clips.
2. Sum the five recording rows and check them against `ALL` for each seed, budget and method. Credit each of the 2,947 annotations at most once for any positive overlap (`any`), at least half the interval (`half`) or the whole interval (`complete`). Each threshold is a separate count.
3. For each classifier, subtract `current` from `relative` within each pooled pair. At 10% review this gives 280–467 more marks reached by the trees and 88–146 fewer by logistic regression. The opposite directions for `any` and `half` held across all 15 seed and budget pairs. With logistic regression, full coverage rose six times, tied twice and fell seven times. At 10%, logistic regression reached more marks in four of the 25 individual file and seed pairs, the same number in one and fewer in 20.
4. Hold the inputs fixed and compare classifiers within each seed. At 10%, logistic regression reached 30–136 more marks than the trees using the clip alone. With the local difference, the trees reached 299–440 more. These ranges span the five matched samples. They measure sensitivity to training samples, with the same labels at a single site.

A separate implementation refitted logistic regression and counted intersections directly against source intervals. It matched all 30 queue hashes and 180 result rows. The public verifier checks the aggregate arithmetic. Reproducing the queue hashes requires the underlying audio features and fitted rankings.

### Review windows

The [review window counts](pacific-windows.csv) test whether the same model rankings yield different results when we limit how much audio comes from each part of a recording. The table contains 360 queues. Each has five recording rows and one pooled `ALL` row. Use the same `seed`, `family` (`trees` or `logistic`), `budget` and `recording` when comparing `method` or `policy`. The two methods are the clip alone (`current`) and the clip plus its difference from the preceding minute’s median (`relative`).

Every queue excludes the first minute of each recording. We preserved feature history across block boundaries, along with the score order and tie breaks within each block. A percentage quota means the stated fraction of eligible clips, rounded up. For every policy, 5%, 10% and 20% review use 16,774, 33,545 and 67,090 slots respectively, with the same totals per file.

| Policy | How we assign slots |
| --- | --- |
| `file` | Take the highest scoring clips across the entire eligible part of each recording. This reproduces the original transfer comparison. |
| `uniform` | Give every ten-minute block the same percentage quota. At 10% review, each full block contributes 12 of its 120 clips. |
| `shifted` | Start with a five-minute block, then continue with ten-minute blocks. |
| `short` | Apply the percentage quota every 100 seconds (20 clips). |
| `hour` | Apply the percentage quota every hour (720 clips). |
| `swapped` | Count the slots each method’s `file` queue uses in each ten-minute block. Give that count to the other method, which retains its own ordering within the block. |

Use the union of selected clips to measure coverage, including when a mark crosses a block boundary. Credit an annotation once per threshold for strictly positive overlap (`any`), at least half the eligible duration (`half`) and all of it (`complete`). The primary test used `any` on pooled `uniform` queues at 10% review. Preserving the original reversal required a gain from the local difference for trees and a loss for logistic regression on every sample. Both classifiers gained on all five samples, so this criterion failed.

#### What the time limit cost

Compare `uniform` against `file` within each method at 10% review. With the local difference, trees reached 187–367 fewer marks and logistic regression ranged from 37 fewer to 18 more. With the clip alone, logistic regression reached 126–183 fewer marks. A positive comparison between inputs under the new rule can coincide with a drop in absolute retrieval.

At 10%, the local difference helped trees on all 25 individual file and seed pairs under `uniform`. It helped logistic regression on 21 pairs and hurt it on four, all from the 23 November 2011 recording. At 20%, the first logistic sample reached nine fewer marks pooled under `uniform`, three fewer under `shifted` and 24 fewer under `hour`. With each fixed percentage policy, both classifiers gained on the pooled half and full duration measures at all three budgets.

#### Separating allocation from ordering

Read four counts for the same classifier, seed, recording, review budget and threshold.

| Count | Policy | Method used for ordering | Source of ten-minute slot counts |
| --- | --- | --- | --- |
| A | `file` | `current` | `current` |
| B | `file` | `relative` | `relative` |
| C | `swapped` | `current` | `relative` |
| D | `swapped` | `relative` | `current` |

Changing allocation first gives **C − A** for the allocation change and **B − C** for ordering. Changing ordering first gives **D − A** for ordering and **B − D** for allocation. Average the two allocation changes and the two ordering changes separately. The averages sum to **B − A**. Half units come from averaging two integer changes.

For example, the first logistic sample at 10% review has pooled `any` counts A = 1,174, B = 1,028, C = 1,015 and D = 1,167. The allocation changes are −159 and −139, averaging −149. The ordering changes are +13 and −7, averaging +3. Together they account for the original loss of 146 marks.

These swaps describe the rankings on this partition. They cannot establish why a classifier favors certain times, how many calls were unmarked, or which policy a listener would prefer. The public verifier checks the file baselines, quotas, counts and swap arithmetic. Reconstructing the selected clips requires the original scores and tie order.

## Casey Station

We used one [Casey archive](https://doi.org/10.26179/31rv-ft61) spanning December 2018 to December 2019. The 187 files correspond to nominal one-hour recording periods on 187 dates. Their actual audio totals 665,314.937 seconds (184.81 hours). Three recordings dated 15, 17 and 19 December 2019 fall after the registry’s stated end date. We retained all three as specified before scoring, using the file inventory and actual sample lengths.

We resampled each complete five-second clip from 1,000 to 250 Hz and used the 64 spectral features described above. Of 132,885 complete clips, 130,641 were eligible after allowing the first minute of each recording for history. No history crossed files.

We excluded every year of Casey data from training. All four fits used one sample of 120,000 clips drawn without replacement from 1,003,860 eligible clips at six other Antarctic sites, with seed 20261215. We used the same boosted trees, logistic regression and input definitions as in the California comparison. We found no exact match between Casey feature vectors and those from the other sites. We broke ties with a shared permutation of the eligible clips using seed 20261216. We saved hashes of all 36 queues before opening the annotations.

### Reading the Casey counts

[Casey counts](casey.csv) give six rows per queue. Each of the two exports, A and B, covers the same archive. The rows for `20` and `20Plus` represent fin whale pulse categories `Bp.20` and `Bp.20Plus`. Their sum within one export gives `both`. Use the queue size (`selected`) once. Keep the two exports separate because their coverage differs and they can mark the same sounds.

| Export | Source selections, 20 | Eligible, 20 | Source selections, 20Plus | Eligible, 20Plus | Total eligible |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 419 | 413 | 104 | 104 | 517 |
| B | 1,944 | 1,912 | 264 | 264 | 2,176 |

We used the two explicit observer exports and checked their file references against the effort sheets. Selection identifiers were unique within each table. We found no duplicate intervals within an export. File-relative boundaries agreed with sample indices to within 0.5 milliseconds. Using the sample indices gave the same coverage counts. Six A marks and 31 B marks ended during the first minute, and one B mark fell in a discarded file tail. All retained marks were fully eligible.

The `file` and `uniform` policies use the whole-recording and ten-minute rules above. Exploratory `month` review pools files by the UTC year and month of their start and redistributes the sum of their individual quotas within each month. All policies selected 6,652 clips at 5%, 13,121 at 10% and 26,239 at 20%. For each classifier, input, export and budget, compare `any` on the combined categories. Whole-recording review reached 19–60 more marks than ten-minute quotas in all 24 comparisons. Monthly pooling beat whole-recording review in 21, tied once and lost twice.

The primary test required higher `any` counts with the local difference for both classifiers in both exports at 10% under ten-minute quotas. All four gained. The full California pattern also required a logistic loss under whole-recording review. That test failed. Check the categories separately as well. On B’s `20Plus` marks, the trees under ten-minute quotas at 10% went from 65 to 63 for any overlap, stayed at 56 for at least half the duration and rose from 30 to 32 for complete coverage.

### Sensitivity to individual dates

[Date sensitivity](casey-sensitivity.csv) compares any overlap at 10% across both categories within each export. Here `both` counts marks reached by both inputs. Subtract `current_only` from `relative_only` to recover the overall change. Wins, ties and losses count dates with eligible marks. A had ten such dates and B had 45. Their busiest dates accounted for 191 and 493 marks respectively.

Keeping the queues fixed, we subtracted each marked date’s contribution in turn. The smallest and largest remaining gains are `omit_low` and `omit_high`. Every ten-minute comparison remained positive. For A with trees, the whole-recording gain fell to zero after one omission.

A separate implementation using the same prepared features reproduced every queue hash and all 216 count rows. The public verifier checks the aggregate arithmetic and omission bounds. Recomputing individual omissions requires date-level results. These comparisons reuse one station and one training sample. Unmarked clips supply no verified negatives, and the archive cannot establish listener performance or a field false-alarm rate.

### Recording dates and first marks

After seeing the Casey annotation totals, we fixed an exploratory test of how widely the selected clips covered the archive. We kept the original 36 queues. Each observer’s marks give a separate assessment of each queue, for 72 comparisons across the three policies. The comparisons share recordings and fitted models.

[Recording dates and groups](casey-breadth.csv) reports three gap definitions for each assessment. Use one gap when counting marks or dates. Each recording comes from a distinct date. Sort eligible intervals within it by start time, breaking ties by end time. A mark counts once if selected clips overlap it for a positive duration.

* `reached` counts marks from either pulse category. It equals `any` for `both` in the [original counts](casey.csv).
* `days_hit` counts dates with at least one mark reached. `first_hit` counts dates where the queue reached the earliest eligible mark. An overlap anywhere in that mark qualifies.
* The earliest mark starts a group. Another group begins when the next mark starts at least `gap` seconds after the latest end of any preceding mark in the recording. `groups_hit` counts groups with any mark reached. `group_first_hit` requires reaching the group’s first mark. These gaps describe the annotations. They cannot establish acoustic silence, animal arrivals or the number of whales.

[Exchanges](casey-exchanges.csv) compares two policies while holding the model, inputs, budget and observer fixed. For dates and earliest marks separately, the starting count plus additions minus losses must equal the ending count. A loss in any of the eight comparisons at 10% review failed the preservation test for that measure. A tie passed even if the policies reached different dates. The table gives wins, ties and losses for the second policy relative to the first.

| Policy change | Budget | Marks | Dates | Earliest marks |
| --- | ---: | ---: | ---: | ---: |
| Ten minutes to file | 5% | 8 / 0 / 0 | 2 / 4 / 2 | 5 / 1 / 2 |
| Ten minutes to file | 10% | 8 / 0 / 0 | 0 / 6 / 2 | 3 / 3 / 2 |
| Ten minutes to file | 20% | 8 / 0 / 0 | 2 / 4 / 2 | 5 / 3 / 0 |
| File to month | 5% | 5 / 1 / 2 | 2 / 4 / 2 | 2 / 1 / 5 |
| File to month | 10% | 8 / 0 / 0 | 5 / 1 / 2 | 6 / 0 / 2 |
| File to month | 20% | 8 / 0 / 0 | 5 / 2 / 1 | 6 / 2 / 0 |

At 10%, three of the six ties in dates between ten-minute quotas and file ranking exchanged one date for another. File ranking reached fewer groups in all eight comparisons with a 30-second gap. That count fell to three with the planned 60-second gap and two with a 300-second gap. A separate implementation matched all 216 rows of the date and group table.

#### Random review under the same quotas

[Random means](casey-random.csv) give expected counts for uniform sampling without replacement inside each quota unit, independently across units. A unit is a ten-minute block, recording or calendar month according to the policy. For each target, count the distinct clips touching its eligible marks in each unit. A date or group can include several marks in the same clip.

With `n` eligible clips, `k` slots and `m` clips touching a target, the probability of missing it in that unit is `C(n − k, m) / C(n, m)`, where `C` counts combinations. Multiply miss probabilities across units, subtract the product from one and sum these hit probabilities over all targets. This calculation gives a mean. It supplies no significance test.

All 72 original assessments exceeded the random mean for marks. In 25, the queue reached fewer dates than the mean. Of those, 24 used A’s marks and one used B’s. Independent exact arithmetic agreed with all 270 published means to within 0.0000000006. The verifier checks the published comparisons and bounds. Recalculating the means from scratch requires the underlying clip memberships.

#### Reserving slots in every recording

We then tried one [reserve rule](casey-reserve.csv) on the same recordings. Reserve the top half of each recording’s file quota, rounded up. Fill the remaining monthly slots with the highest-scoring unselected clips in that month. At 10% review this reserved 6,652 of 13,121 slots. The 12 new queues are separate from the random comparisons. An independent check matched all 12 queue hashes and 72 aggregate rows.

The rule had to beat file ranking on marks without losing dates or earliest marks in all eight comparisons at 10%. Only four passed. Three passed at 5% and seven at 20%. Against unrestricted monthly ranking it reached 19–79 fewer marks in every 10% comparison. The same results that suggested trying a reserve informed this exploratory test.

## Cape Cod Bay candidate replay

[Timestamp inventory](cape/timestamps.csv) counts records, distinct whole-second values and distinct millisecond suffixes by UTC date. All 7,279 records on 8 April 2008 had zero whole seconds within the minute. We excluded that date before refitting. Five remaining dates in 2008 trained the models, three set thresholds and eight in 2009 formed the test. The reverse split trains on six dates in 2009, sets thresholds on two and evaluates eight in 2008. Both splits reuse the same array and dates.

[Daily counts](cape/daily.csv) sum to [yearly results](cape/summary.csv) within each policy and ranking method. We treated `ClipCheck` as a proxy for analyst acceptance. The field lacks an independently verified definition. Rows with missing labels and repeated records were excluded from grading. The unit is a detector candidate. The replay cannot measure sounds the detector missed.

* `raw` ranks by the original classifier score. `current` uses both detector scores. `history` adds timing, counts and confidence from strictly earlier alerts within 30 minutes on the same day. The exploratory `priority` rule promotes strong current alerts after a minute without a qualifying alert and fills remaining slots by history score.
* `matched` uses the daily number selected by the frozen raw threshold for all rankers. `frozen` applies each ranker's calibrated threshold. `pooled` uses the test labels to target at least 90% recall across the test year.
* `confirmed` counts selected positive rows. `targets` counts distinct confirmed timestamps after a gap longer than 60 seconds since the previous confirmed timestamp that day. The first confirmation each day is excluded. `recovered` counts targets with at least one confirmed candidate selected at that exact millisecond. Subtract it from `targets` to obtain misses.

## Data sources and credit

Credit for the recordings and annotations belongs to the research teams listed in the following source records, released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

* The Australian Antarctic Data Centre hosts the [IWC-SORP Antarctic blue and fin whale library](https://doi.org/10.26179/5e6056035c01b). See the [original study](https://doi.org/10.1038/s41598-020-78995-8), [BioDCASE development release](https://doi.org/10.5281/zenodo.18832958) and [label documentation](https://biodcase.github.io/challenge2026/task2). The analysis combined an [eight-deployment FLAC conversion](https://huggingface.co/datasets/Emulated-Inc/sci-antarctic-whale-calls-new-mooring/tree/161c87b0f6c2ae0c67efee20b21ff862f67a08a1) with three original WAV deployments. Encoding and clipping differ between sources.
* The [TemporalContext-2021 fin whale archive](https://doi.org/10.5281/zenodo.4661495) and [associated study](https://doi.org/10.1098/rsif.2021.0297) describe the California data. NOAA Channel Islands National Marine Sanctuary supported data collection. The Scripps Institution of Oceanography Marine Bioacoustics Research Collaborative operated the equipment.
* The Australian Antarctic Data Centre hosts [Multi-observer passive acoustic recordings, analyst annotations, and automated detections for Antarctic blue and fin whale calls, Casey Station 2019](https://doi.org/10.26179/31rv-ft61) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived the review queues and aggregate counts from the recordings and annotations.
* The [Cape Cod Bay validated acoustic dataset](https://doi.org/10.5281/zenodo.20059427) supplies the detector candidate labels. The [DCLDE workshop report, pages 144–145](https://www.dclde2024.com/site/assets/files/1067/abstract_final_v4.pdf#page=144) describes the validation trial.

Grokagora derived the clip labels, defined the comparisons, trained the ranking models and produced the aggregate tables and figure. These exploratory analyses are independent of the official challenge evaluation. No source endorsement is implied.
