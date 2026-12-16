# Which way did the five-second clip play?

[Raw reversal check](pacific/boundary-results.md) · The symmetric conversion retained 78.42% accuracy in Antarctica and 79.75% in October in the Azores. We checked two groups for sensitivity to the resampling grid and recording offsets.

A frozen bank of three descending sweeps chose the chronological orientation of **81.48%** of five-second clips containing a marked fin whale pulse midpoint, counting ties at half credit. There were 62,222 correct decisions, 12,637 errors and 3,901 ties across 78,760 marked clips. Randomizing phase within the input clips reduced accuracy to **49.98%**. The rule achieved **51.21%** over all 2,503,998 eligible clips, including those without a marked pulse midpoint.

## What was measured

The scorer receives 500 binary comparisons for one five-second clip. It computes the largest squared correlation magnitude with any of three known descending sweeps, then repeats the identical calculation after reversing the 500 bits. The higher score determines orientation. A tie gives half credit. The rule uses no fitted coefficients and never sees the annotations. A single clip contributes a single paired decision. Reversing the bits preserves their count, autocorrelation at each lag, and Fourier magnitude. The experiment asks how much directional information survived encoding.

Encoding the clip still requires the waveform and the scale of a block of up to five minutes from the same recording. The primary zero-phase encoder avoids imposing the time direction of a causal filter. It has the same frequency gain as the published one-bit encoder, with a different phase response and symmetric boundaries. The timing check randomizes the phases of each five-second input, preserving its amplitude spectrum, then encodes and scores those same clip indices. A single random realization removes many kinds of structure at once.

Labels enter only the evaluation. Each eligible five-second clip containing one or more clipped pulse midpoints counts once. The same-file reference uses clips with no overlapping target mark, including partial overlaps in the exclusion. Each file's reference accuracy is weighted by its number of marked midpoint clips. Every marked file had references available. The [first plan](playback-plan.md) preceded the Antarctic and October clip-level measurements. The [transfer plan](playback-transfer-plan.md) followed those measurements and preceded the four additional comparisons. We had already used these archives for other purposes, including choosing the encoder settings. This is exploratory evidence on known recordings. The result cannot establish an animal's intended message or the detection rate on unreviewed audio.

## Results by archive

| Group | Marked clips | Correct | Wrong | Tied | Accuracy | Date or file interval | Matched reference | Random phase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Antarctic collection | 16,039 | 12,353 | 3,361 | 325 | 78.03% | 76.40–79.64% | 54.98% | 50.43% |
| Azores, October | 9,510 | 7,534 | 1,899 | 77 | 79.63% | 77.35–82.10% | 46.21% | 50.23% |
| California | 2,942 | 2,303 | 623 | 16 | 78.55% | 71.86–83.04% | 52.54% | 49.42% |
| Stellwagen | 36,981 | 30,913 | 2,696 | 3,372 | 88.15% | 86.86–89.39% | 50.90% | 49.96% |
| Additional Casey recordings | 1,805 | 1,354 | 412 | 39 | 76.09% | 71.13–79.71% | 52.25% | 47.09% |
| Azores, December | 11,483 | 7,765 | 3,646 | 72 | 67.94% | 59.86–76.22% | 45.49% | 49.80% |

The six groups include overlapping locations. October and December use the same Azores station. Additional Casey audio comes from a location in the original Antarctic collection. The two observers on those additional recordings were evaluated separately and as a union of marked clip IDs. The pooled figure uses only the union and counts each California recording once. Stellwagen supplies almost half of the marked clips. Removing it leaves 75.57% accuracy over 41,779 clips. The unweighted mean over the six groups is 78.07%.

Site variation is substantial. Among the original Antarctic locations, accuracy was 74.31% at Balleny Islands, 75.34% at Casey, 75.47% at Elephant Island and 85.23% at Kerguelen. Both clips at Greenwich were correct. Maud Rise had 13 correct out of 28. Ross Sea had no eligible fin pulse marks.

Intervals are the middle 95% of 5,000 paired resamples of recording-start dates within deployment, or recording files for California. Draws with no marked clips do not define accuracy. October retained 4,980 of 5,000 draws and has just five selectively labeled dates. Alternative clustering by the four California deployments gave 69.16–82.74%. We report two-sided exact sign tests on dates with unequal vote totals as diagnostics. Dates may be dependent. On marked clips the Antarctic collection had 196 date wins, 16 losses and 7 ties, compared with four wins and one loss in October. The corresponding nominal sign-test probabilities were 1.47 × 10⁻⁴⁰ and 0.375. No adjustment for the many comparisons is implied.

When at least 100 positive clips were present, a majority vote over all eligible clips oriented all 59 qualifying Antarctic dates and all four October dates correctly. The same procedure won only two of seven December dates. With ordinary causal encoding, the all-clip vote lost on all four qualifying October dates. This subgroup was selected using labels, and its behavior depends on archive and encoder.

## Independent checks

A separate implementation derived the zero-phase frequency response from the bilinear Butterworth formula, repeated thresholding and used direct complex correlations. It recovered every one of the 78,760 marked clip decisions exactly. The replay shares source recordings and annotations with the main calculation.

The three sweeps run from 30 to 15 Hz over 2.25 seconds, 28 to 16 Hz over 1.2 seconds and 24 to 15 Hz over 0.9 seconds. We rounded squared correlation peaks to 11 decimal places before assigning votes. The [matched waveform comparison](alternatives-counts.csv) tests the effect of removing the first sweep or replacing all sweeps with an overall frequency trend. Both tests retain a prior preference for decreasing frequencies.

[Rebuild the initial playback votes](playback-standalone.md) · [Site comparisons and data sources](README.md) · [Initial date counts](playback-days.csv) · [Additional groups](transfer-days.csv)
