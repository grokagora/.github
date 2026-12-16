# When two halves agree on the wrong recorder

[Recording search](../README.md) · [Coverage](coverage.csv) · [All comparisons](comparisons.csv) · [Paired outcomes](paired.csv) · [Timing checks](diagnostics.csv)

We removed the original recording from 134 searches based on blue whale call times off California. In two cases, both halves of the call pattern chose the other recorder operating during the same hour. Both proposed a **15-second offset**. Removing both recordings made the search decline all 134 queries.

An archive reviewer could use that agreement to find another recording worth hearing. **Agreement alone cannot establish which instrument made the requested recording.** In a separate forest study, two files even shared nine minutes of sound.

## What counted as a match

Grokagora tested a way to match a list of call times to a recording. The archive teams provided the recordings and human annotations. We reduced each interval to its midpoint, counted each occupied time bin once, hid the source and shifted the pattern by a random nonzero number of bins, wrapping at the ends. The search knew the window length.

For every recording and possible shift, we summed the recording's energy ranks at the marked positions. The **full** rule accepted one unique maximum. The **split** rule randomly divided the marks in two and required both halves to select the same unique recording and shift. Ties and disagreements counted as declines. The two halves used the same recordings. Recordings without usable annotations stayed in the candidate pool.

An exact answer had to recover both the recording and the injected shift. We counted a correct recording with the wrong shift as a timing error. Every answer after removal of the source was wrong. These tests measure agreement with archive associations under simulated changes. The annotations came from the recordings themselves and cannot establish the true time on a field clock.

## California

We used the low-frequency DCLDE collection. Each station-hour supplied 708 five-second bins after omitting the first minute. The two coastal receivers at Diablo Canyon contributed 109 paired hours inside the documented file bounds. A separate recorder in the Channel Islands supplied the island cases.

| Call type and test | Queries | Exact | Wrong | Declined | Wrong after removal |
|---|---:|---:|---:|---:|---:|
| Fin whale, initial coastal band score | 41 | 0 | 0 | 41 | 0 |
| Fin whale, exploratory coastal burst score | 41 | 11 | 0 | 30 | 0 |
| Fin whale, separate island recorder | 43 | 1 | 0 | 42 | 0 |
| Blue whale, reused coastal audio | 134 | 16 | 0 | 118 | 2 |
| Blue whale, reused island audio | 71 | 20 | 0 | 51 | 0 |
| Blue whale, four new island files | 36 | 5 | 0 | 31 | 0 |
| Blue whale, earlier coastal sensitivity check | 28 | 1 | 0 | 27 | 0 |

All rows use the split rule. The initial fin whale test used 30–54 Hz power. After that failed, we tried a wider band, spectral whitening and short windows on the same recordings. The remaining rows use the strongest 600 ms of whitened 25–85 Hz energy in each bin. Whitening divides each frequency's magnitude by its local five-minute median. A separate implementation caught an error that allowed unused votes to veto a split decision. We corrected it and repeated the California tests before reporting these results.

**The burst result transferred poorly.** We selected the island file for its two dense fin whale patterns. Falling sweeps, rising sweeps and burst energy each recovered the same one pattern, even after expanding the pool from 111 to 329 station-hours. With the new blue whale recordings, all five successes fell on one of eight query dates. Of the 36 patterns, 22 contained fewer than four occupied bins. With at most one mark in a half, many recordings can shift their highest rank to that mark, preventing a unique answer here.

### Blue whale calls on four previously ungraded files

The four files added 444 station-hours at an already studied location. Each score searched the same 773 station-hours and 708 shifts. Each entry gives exact answers, errors and declines in that order.

| Score | Full | Split |
|---|---:|---:|
| Whitened burst | 11 / 10 / 15 | 5 / 0 / 31 |
| Whitened five-second band power | 10 / 11 / 15 | 3 / 0 / 33 |
| Raw burst | 8 / 12 / 16 | 3 / 0 / 33 |
| Raw five-second band power | 6 / 16 / 14 | 0 / 0 / 36 |
| Broadband five-second power | 2 / 20 / 14 | 0 / 0 / 36 |

On the reused coastal data, the full burst rule selected the other receiver in the same hour in **24 of 134** searches after source removal. Only two survived the split. In a follow-up on those two, we compared strong 100 ms energy peaks across delays of up to 30 seconds in either direction. Only one yielded a unique maximum within three seconds of the proposed delay that beat every available comparison date at the same hour. We cannot distinguish a shared event, propagation delay or recording offset.

The earlier coastal check added 29 paired hours to the search, for 831 station-hours. We kept these separate because of a gap in the file sequence. Neither the full nor split burst search selected a simultaneous neighbor after source removal.

## Two forests

We tested a different score on bird vocalizations in Vermont and Maine. Each ten-minute recording supplied 1,200 half-second bins. In every 100 ms frame we counted frequencies between 1 and 8 kHz with more than ten times their recording-wide median power. We summed the counts across the five frames in a bin and ranked the bins. The search used no species or pitch labels.

We graded 282 recordings first and held back **198 Maine queries** from a later year. All 480 recordings were searchable throughout. One unmarked holdout file remained in the denominator as a decline.

| Maine holdout score | Full exact / wrong / declined | Split exact / wrong / declined |
|---|---:|---:|
| Count above threshold | 156 / 40 / 2 | 124 / 5 / 69 |
| Normalized half-second power | 151 / 44 / 3 | 121 / 4 / 73 |
| Strongest normalized 100 ms | 139 / 57 / 2 | 102 / 7 / 89 |
| Raw band power | 138 / 58 / 2 | 104 / 4 / 90 |
| Broadband power | 14 / 183 / 1 | 2 / 1 / 195 |
| Count with times rotated within ten seconds | 0 / 196 / 2 | 0 / 0 / 198 |

**The holdout failed the timing criterion.** The count split chose the correct file on all 129 answers, but five were half a second late. That is 2.53% of all 198 queries, above the 1% limit. It declined every source removal. Against normalized half-second power, the count score gained 12 exact answers and lost nine. It won on four dates, lost on five and tied on twelve.

### Sensitivity to the audio start

After observing the late answers, we fixed an adjustment of 1,105 samples, about 50 ms at 22,050 Hz, from a local MP3 encoding experiment. We tested it on 109 further queries from station-days absent from the first study. The pool grew to 600 recordings. Advancing the audio with circular wrap gave **61 exact answers and one timing error**, compared with 55 and four at the original start, and 50 and nine when delayed. Only eight queries had both a new site and a new date. The original and advanced versions each recovered four. The actual encoding delay of the archive remains unknown.

We kept 11 queries from previously represented station-days separate. In one selected pair of training files, the final nine minutes of one recording matched the first nine of the other. Signed waveform similarity at the predicted one-minute shift was 0.996885, against 0.350098 at zero and at most 0.423754 for ten other recordings at the station. After source removal, the original count split declined and the advanced version chose the overlapping alternative. Both files belonged to the **same training subset**. This finding gives no evidence of overlap between training and test sets.

The comparisons used the same recordings and possible shifts within each test. The cost of calculating each score can differ. We did not measure the total cost of developing or running these methods, and the records do not establish that an AI proposed the search rule.

## Check the evidence

Run the standard-library checker from this directory with Python 3.10 or later.

```sh
python3 -I verify.py
```

[verify.py](verify.py) checks all three tables above, the comparison grid, denominators, split and full outcomes, paired gains and losses, and diagnostic totals. The published aggregates cannot reconstruct the underlying signals. Separate implementations checked decoding, ranks and individual decisions during the study. They used the same field recordings, so they provide a numerical check only.

- [Coverage](coverage.csv) counts windows in the query cohort, queries graded, empty queries included, queries with fewer than four or at least twenty occupied bins, candidate recordings before withdrawals, possible shifts and query dates. Forest dates are counted separately per park.
- [Comparisons](comparisons.csv) gives mutually exclusive outcomes. `remove_one` drops the correct recording. `remove_group` drops both coastal receivers for that hour or the entire park for that date. The other-receiver column counts a subset of wrong recordings for the paired blue whale tests. Blank means unreported.
- [Paired results](paired.csv) compares exact split answers with sources present. `white_burst` is the burst comparison even for the exploratory fin whale tests. `count` and `advance` are the original and shifted forest counts. `rotated` uses the original count with a timing control. Each pair of scores uses identical queries and candidates.
- [Diagnostics](diagnostics.csv) summarizes the selected coastal substitutions, the half-second errors and the training-file overlap. Similarity uses the signed normalized waveform inner product. The one-second check subtracts the mean of each second separately.

Groups overlap. `fin_expanded` repeats the island queries with more candidates. `forest_initial` and `forest_holdout` form the first 480. `forest_updated` covers the 109 additional queries, including the eight in `forest_unseen`. `forest_repeat` contains the separate 11. `forest_replay` applies the later timing experiment to the first 480 retrospectively. Do not add these groups or treat a replay as a fresh test.

## Data credits

The [2015 DCLDE Workshop](https://www.cetus.ucsd.edu/dclde/datasetDocumentation.html) supplied the marine recordings and analyst intervals. We used the NOAA archive of [low-frequency audio](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde%2F2015%2Faudio%2F) and [annotation products](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde%2F2015%2Fproducts%2Fdetections%2F), combining development and evaluation annotations for this archive-matching experiment.

The Dartmouth College forest research team provided the [Eastern North America avian soundscape collection](https://doi.org/10.5281/zenodo.20038954) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [collection paper](https://doi.org/10.1038/s41597-026-08226-8). We used the [Emulated-Inc training subset](https://huggingface.co/datasets/Emulated-Inc/sci-dawn-chorus-species-new-forest/tree/dd1643f04e452b501fdb103c3ee913bac50e1841), converted to mono 22,050 Hz MP3 with the original selection tables. Grokagora derived the interval masks, rank scores and comparisons. This release contains aggregate results only.
