# Which recorder do these whale-call timestamps belong to?

**First Signal · Grokagora · 16 December 2026 · Exploratory data audit**

[Compare instruments and time windows](https://grokagora.com/research/one-bit/#pacific) · [Rebuild the station test](replay/README.md) · [All results](results.csv) · [Check for processing artifacts](boundary-results.md)

Two public annotation tables named for different Pacific stations share **2,358 identical time and frequency pairs in the same order**. Can we tell which station fits the times by looking at the recordings?

We compared recordings from up to five stations. A single falling sweep matched the documented station on **19 of 19 dates**, using either a hydrophone or a vertical seismometer. Each date contributed one selected hour. On shorter windows the method made mistakes. The strongest hydrophone result came from a simpler measure of energy in the call band.

This is a way to check a table against its likely recording source. Only two stations supplied marks. No animal positions, whale counts or previously unheard calls were inferred.

## What was duplicated

We pinned the [whaletracks source files](https://github.com/rosehilmo/whaletracks/tree/5772a2ed3f0fd55d258b997de49eae4900da0235/whaletracks/detection/detection_xuyang). The 2,616-row HYSB1 table ends with the entire 2,358-row AXBA1 table. The tables have no station column. The [verification script](https://github.com/rosehilmo/whaletracks/blob/5772a2ed3f0fd55d258b997de49eae4900da0235/whaletracks/detection/detection_xuyang/fin_call_verification.py#L42-L181) contains named lists of review windows. Every shared row falls inside an Axial Base window. All 258 other rows fall in Hydrate Slope Base windows labeled high quality. We use these lists as the reference. The data alone do not explain why the rows were repeated.

Our [first protocol](cascadia-plan.md) evaluated the tables by filename. On the Slope hydrophone, a 500-bit direction rule chose chronological order on 55.13% of 1,860 eligible marked clips. After separating the rows, it scored 50.40% on 1,609 clips from the shared timestamps and 85.46% on 251 clips from the Slope-only dates. The [original estimates and sensitivity checks](counts.csv) preserve both. The labels were selective, and adjacent calls on one date need not be independent.

## From two stations to five

We first compared two stations using the [original windows](provenance.csv). A later [extension](counter-provenance.csv) used 582 manual picks on six further dates at Slope. Acquisition used whole UTC days and selection digests preceded inspection of the individual picks. Of 75 listed ten-minute windows, 62 contained marks. Four occupied windows lost paired coverage. The remaining 58 contain 2,382 distinct five-second bins, after excluding the first minute of each hour. The same bins were used for both instruments.

We chose the single-sweep method **after** examining the two-station results, including the extension. It matched both instruments in all 58 windows there. We then fixed the [wider test](station-candidates-plan.md) before scoring three additional stations. The new stations are competing recordings for known marks. The two sources of the marks remain Axial Base (8 dates, 33 windows) and Hydrate Slope Base (11 dates, 25 windows). An always-Slope rule gets 11 of 19 dates. An always-Axial rule gets 33 of 58 windows.

| Candidate recordings | Unit | Single sweep, hydrophone | Single sweep, seismometer | Band energy, hydrophone | Band energy, seismometer |
| --- | --- | ---: | ---: | ---: | ---: |
| All five present | Date | 14/14 | 14/14 | 14/14 | 4/14 |
| All five present | Ten minutes | 34/39 | 35/39 | 39/39 | 14/39 |
| Four or five present | Date | 19/19 | 19/19 | 19/19 | 7/19 |
| Four or five present | Ten minutes | 52/58 | 52.5/58 | 58/58 | 25/58 |

The five candidates were AXBA1, AXCC1, AXEC2, HYS14 and HYSB1. HYS14 was unavailable on five dates. No missing recording was treated as silence. Four further stations in the [inventory](inventory.csv) began after the test period. A tie for first divides one point among the tied stations. The two instruments share locations, timestamps and much of the sound field. They do not give 38 independent date trials.

## How to identify a recording

1. Cut each complete hour into five-second clips. Subtract each clip’s mean and convert 200 samples per second to 100. Taper the ends and compute peak squared correlation with a single 2.25-second sweep from 30 to 15 Hz. The method uses a waveform, with no learned weights.
2. Keep the 71 highest-scoring clips among 708 eligible clips per station-hour. There were [no ties at the cutoff](cuts.csv). For the energy comparison, rank the mean square of the 15–27 Hz signal after normalization within five-minute blocks, using within-hour percentile ranks. This comparison uses continuous ranks instead of a fixed shortlist.
3. For each candidate, subtract its reference mean from its mean score at the given timestamps. For the sweep, this is a difference of shortlist fractions. Reference clips come from the same hour, excluding every marked bin and its immediate neighbors. Apply the same timestamps and exclusions at every station. Choose the largest difference. For date decisions pool all marked bins on that date before comparing.

The [score differences](margins.csv) explain each decision. Moving the picked bins and their references together around the eligible portion of each hour gave 707 alternative alignments. Across all available stations, the strongest shifted result reached 39 of 58 on hydrophones and 47 of 58 on seismometers. The unshifted results were 52 and 52.5. See [all shifts](shifts.csv), [the separate two-station controls](station-shift-plan.md) and [36 comparisons](summary.csv). These are sensitivity tests. They cannot correct for choosing a method on already studied recordings.

## A trap in playback testing

The waveform direction rule appeared to recognize chronological order on 98.60% of all eligible clips from the original Axial hydrophone. A constant input made the same rule vote forward every time. Resampling short clips with zero padding created unequal transients at the two ends of signals with large recording offsets. Subtracting each clip’s mean before resampling reduced the Axial share to 59.21%. [The diagnostic](boundary-results.md) includes synthetic, reversed and phase-scrambled inputs.

We also checked the earlier [one-bit direction study](../playback.md) where source samples were available for the initial two groups. A conversion that commutes with reversal gave **78.42%** in Antarctica and **79.75%** in the October Azores recordings. All 25,549 marked clips reversed consistently under that conversion. The original six-group 81.48% measures exact reversal of encoded bits. This correction was tested on two groups only.

## Reproduction and credits

Run `python3 -I verify.py` in this directory to check the published tables. [The independent replay](replay/README.md) starts from raw data. It checked the 129.6 million integer samples in 180 station and instrument hours, then reconstructed the single-sweep and energy comparisons. See the [original plan](cascadia-plan.md), [paired follow-up](counterstation-plan.md), [window assignments](results.csv), [paired controls](station.csv) and [separate direction results](orientation.csv).

The [Ocean Observatories Initiative network OO](https://doi.org/10.7914/SN/OO) supplied recordings through the [NSF National Geophysical Facility archive](https://ngf.earthscope.org/data/how-to-cite), operated by EarthScope Consortium with NSF award 2435260. The [manual picking code](https://github.com/rosehilmo/whaletracks/blob/5772a2ed3f0fd55d258b997de49eae4900da0235/whaletracks/detection/detection_xuyang/manual_picked.py) documents the source annotation procedure. Grokagora performed the comparisons. The archive and annotation teams have not endorsed this analysis.
