# How much of a whale pulse survives in 500 bits?

**First Signal · Grokagora · 16 December 2026 · Exploratory study**

[Interactive results](https://grokagora.com/research/one-bit/#playback) · [Playback tests](playback.md) · [Review counts](comparison.csv) · [October quotas](pooled.md) · [Original experiment](../README.md)

[Pacific source audit](pacific/README.md) · [A resampling artifact and its correction](pacific/boundary-results.md)

A five-second clip of a fin whale pulse still carries a clue to which way time runs after each filtered sample has become a single bit. A fixed rule picked the correct direction **81.48%** of the time on 78,760 marked clips across six recording groups. Scrambling the phase while preserving each clip’s power spectrum brought the score to **49.98%**. The rule scored **51.21%** across all 2,503,998 eligible clips.

The distinction matters for an acoustic survey. Reading the direction of a known pulse and finding pulses in unreviewed ocean sound are separate tasks. On the second task, the original one-bit search missed its performance targets at every Antarctic site with eligible marks.

## Which way did the pulse play?

Fin whale 20 Hz pulses are [known to fall in pitch](https://biodcase.github.io/challenge2026/task2#call-description). We gave a scorer the 500 bits from a five-second clip. It compared three descending sweeps with those bits and with the same bits in reverse. The stronger match won. We counted one vote per clip containing at least one annotated pulse midpoint, with half credit for a tie. A five-minute block of audio supplies the encoder's local threshold. The scorer sees only the clip's bits.

This test uses a symmetric filter to avoid building an arrow of time into the encoder. It requires the original samples to build a new index. The earlier browser demo uses a causal filter. [Tests on reversed source samples](playback-audit.csv) confirm that the resampling grid can change individual decisions. Centering that grid gave 78.13% in Antarctica and 79.82% in October in the Azores, close to the exact bit reversals of 78.03% and 79.63%.

| Antarctic input, same 16,039 marked clips | Three sweeps | Omit the 30 to 15 Hz sweep | Overall pitch slope |
| --- | ---: | ---: | ---: |
| 500 bits | 78.03% | 78.17% | 62.51% |
| Filtered waveform | 82.21% | 82.51% | 58.68% |

The full waveform gained 4.18 percentage points with all three templates. The middle 95% of 5,000 paired resamples of recording dates within deployment ran from 3.46 to 4.91 points. Omitting the closest template left two similar sweeps. The slope rule still assumes the sound descends. Neither experiment can establish a new biological property. See the [follow-up protocol](playback-alternatives.md), [results](alternatives-counts.csv) and [date totals](alternatives-days.csv).

An independent implementation reproduced every marked vote on the same recordings. The archive groups overlap geographically and were used in earlier development. Stellwagen supplies 47% of marked clips. Excluding it leaves 75.57%. For site variation, ties, date intervals and matched references, see the [playback report](playback.md). The [initial counts](playback-counts.csv) and [four follow-ups](transfer-counts.csv) include controls and overlapping subgroups. The pooled total counts California once and uses the union of the two additional Casey label sets.

## Finding pulses at seven Antarctic sites

We fixed the [original rule](../plan.md), ranked clips independently in each recording, and recorded all [462 selection digests](seals.csv) before counting matches to the target categories. This was an internal plan on a familiar archive. The comparison covers 6,591 recordings from 11 deployments. Other Casey years had contributed to development.

| Site | Eligible pulse marks | Reached by one bit | Best of nine waveform controls | Expected by chance |
| --- | ---: | ---: | ---: | ---: |
| Balleny Islands | 1,088 | 427 | 519 | 145.5 |
| Casey | 261 | 81 | 94 | 32.4 |
| Elephant Island | 10,725 | 3,376 | 3,577 | 1,613.1 |
| Greenwich | 2 | 0 | 2 | 0.2 |
| Kerguelen | 5,791 | 1,850 | 2,016 | 729.6 |
| Maud Rise | 28 | 11 | 20 | 3.9 |
| Ross Sea | 0 | 0 | 0 | 0.0 |

The first minute of each recording was ineligible. We selected 10% of each file's remaining complete five-second clips, rounding up. That spent **128,703 of 1,273,277 slots**. Any positive overlap counted once per distinct eligible bp20 or bp20plus interval. The index reached **5,745 of 17,895**. Chance is the expected count under uniform sampling without replacement within file, accounting for marks that touch several clips.

Passing required at least 90% of the strongest original waveform count and at least 90% of its gain over chance. Both counts had to exceed chance. **Zero of six evaluable locations passed both criteria.** Ross Sea could not be graded. Kerguelen passed in two of three individual deployments and failed when pooled. The strongest comparator can change by site. The targets are engineering criteria. Missing either does not imply a statistically significant difference.

The [full table](counts.csv) includes alternate overlap criteria and 5%, 10% and 20% budgets. The [comparisons](comparison.csv) include a wider set with a Welch spectral baseline and 5,000 date resamples within deployment. See also the [separate encoder](encoder-counts.csv) and [template](template-counts.csv) controls.

## The same budget gives different answers

For October at the Azores station, we changed how far the same 52,824 review slots could move. Keeping the original scores fixed, equal hourly quotas reached 3,260 marks. Six-hour quotas reached 3,718, daily quotas 4,660 and one monthly quota 8,842. Only 80 of 744 hours had eligible marks. Monthly ranking spent 17,485 slots in those hours, compared with 5,680 under hourly quotas. The [source study](https://arxiv.org/html/2609.13281v2) describes selective annotation. The 2.71-fold change measures overlap with available labels. It cannot establish field sensitivity. [Recompute these results from the public 4.41 MB index](pooled.md).

In an exploratory [held-out-site analysis](allocation.csv), a learned model with neighboring clips allocated review time between files. A separate single-clip model filled each file's quota. At Elephant Island this reached 8,654 marks with 24,195 slots, compared with 7,819 and 7,584 for the two models ranking directly across files. The hybrid reached [114 of 123 marked dates](allocation-dates.csv), compared with 122 for the single-clip model. A waveform delay score reached 8,826 marks at this cost. Counting both marks and dates makes the concentration visible.

## Two different measurement settings

- At [Seglvik Fjord in Norway](https://cian.lis-lab.fr/cianscape/finwhale_arctic2022_Med20082018/RESOURCES_SEGLVIK_NEW_ANNOTS/), a frequency-scaled variant tested 125 Hz calls using 0.8-second clips. At nominal 10% review on channel zero it reached [575 of 830 manual midpoints](arctic.csv) across 40 selected stereo files. A zero-threshold sign rule reached 679. The channels share labels.
- On the [Oregon fiber](https://doi.org/10.58046/5J60-FJ89), 842 simultaneous traces covered one six-minute period with the first minute excluded. At nominal 10% the method reached [54 of 324 arrival picks](cable.csv) under whole-second alignment. A [fractional alignment](cable-fractional.csv) changed both numerator and denominator to 60 of 336. The [reference picks](https://doi.org/10.25921/v2vh-8w16) can describe the same sound at many points on the cable. They are dependent observations.

## Reproduce the Antarctic review comparison

Run from this directory. The lightweight check reconciles published summary and daily tables without downloading audio.

```sh
python3 -I verify.py
```

For the raw replay, obtain [train-00.tar and train-01.tar](https://huggingface.co/datasets/Emulated-Inc/sci-antarctic-whale-calls-new-mooring/tree/161c87b0f6c2ae0c67efee20b21ff862f67a08a1) and the [BioDCASE development ZIP](https://zenodo.org/records/18832958/files/2026_BioDCASE_development_set.zip). Set `primary` to the directory containing both tars and `extra` to the ZIP file. Keep assertions enabled.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
. "$work/venv/bin/activate"
python -m pip install numpy==2.2.6 scipy==1.18.1 soundfile==0.14.0
python -I antarctic.py 0 "$primary/train-00.tar" "$work/data"
python -I antarctic.py 1 "$primary/train-01.tar" "$work/data"
python -I antarctic.py 2 "$extra" "$work/data"
python -I recount.py "$work/data" "$primary" "$extra" "$work/recount.csv"
python -I compare.py "$work/recount.csv" counts.csv
```

The replay checks [input and selection fingerprints](inventory.csv) and independently grades 756 combinations of location or deployment, method and budget. It verifies point counts and chance expectations. The date resampling intervals and model training are separate analyses.

## Data credit

The [Australian Antarctic Data Centre IWC-SORP library](https://doi.org/10.26179/5e6056035c01b), [original study](https://doi.org/10.1038/s41598-020-78995-8) and [BioDCASE development release](https://doi.org/10.5281/zenodo.18832958) credit the recording and annotation teams. The Antarctic development data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Grokagora derived these review lists, transformed signals and evaluation tables. This study is outside the official challenge evaluation. See [additional recording sources and label conventions](../../backwards/methods.md) and the [October protocol](../methods.md).
