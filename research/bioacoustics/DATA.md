# How to check the bioacoustics results

From this directory, run the following command with Python 3.9 or later.

```sh
python3 -I verify.py
```

[The verifier](verify.py) uses the standard library and resolves files relative to itself. It runs offline. It checks row keys, reconciles subtotals, recomputes the duration crossings and compares matched queues across sites, recordings, seeds and dates. It also checks the direction and size of the headline changes.

The tables contain aggregate results. Reconstructing the audio features, fitting the classifiers, reranking clips and redoing the resampling would require the underlying observations and analysis code. This package contains no audio, individual annotations, analyst identifiers or model weights.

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

[Transfer controls](pacific-seed-controls.csv) repeat the comparison for training seeds 20261215 through 20261219. The first seed gives the reported reference comparison. The `median` control adds the preceding median as a separate input. The `distant` control subtracts a one-minute median from approximately half a file away, which can include later audio. The five files, five seeds and three budgets give 75 paired comparisons on reused recordings. These comparisons measure sensitivity to training samples and queue sizes.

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
* The [Cape Cod Bay validated acoustic dataset](https://doi.org/10.5281/zenodo.20059427) supplies the detector candidate labels. The [DCLDE workshop report, pages 144–145](https://www.dclde2024.com/site/assets/files/1067/abstract_final_v4.pdf#page=144) describes the validation trial.

Grokagora derived the clip labels, defined the comparisons, trained the ranking models and produced the aggregate tables and figure. These exploratory analyses are independent of the official challenge evaluation. No source endorsement is implied.
