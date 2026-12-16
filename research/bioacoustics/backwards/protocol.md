# Does a falling-pitch detector need the arrow of time?

16 December 2026. A rising-sweep control retained much of the original score on the first three archives. That observation motivated this test. California, Casey and Stellwagen are exploratory. Use the same frozen procedure at [SJO03 in the Azores](https://arxiv.org/abs/2609.13281) without using its annotation rows to choose a score or quota. Keep every failure visible.

## Review and controls

Use the same [three falling sweeps](pulse-plan.md), 100 Hz five-second waveforms, block-wise background, scoring and per-recording quotas. For each clip compare forward with the same samples in reverse order. Time reversal is within each five-second clip, after resampling. Preserve the original clip grid and evaluate against the same marks. Use identical fixed tie breaks. Keep the 5%, 10% and 20% budgets. Compare:

* Total annotated intervals touched, half and complete coverage, and the number reached both ways or only in one direction. Report the overlap between selected clip sets as well. The primary metric is any positive-duration overlap at 10%.
* A Fourier phase control. Preserve the amplitude of every frequency bin of the tapered clip, randomizing phases independently before whitening, with three fixed seeds 20261216 through 20261218. Leave DC and Nyquist real and unchanged. Compare the three results separately.
* A magnitude-only control using mean whitened power from 15 through 30 Hz divided by the same broadband denominator. Keep the previously specified energy, flank and single chirp controls.
* Verify that the detector actually prefers descending synthetic pulses to their reversed versions. Add each of the three exact templates, equal amplitude, to separate five-second white-noise clips at the center. Pair with their reversals, seed 20261216. Use 600 clips per template in sixty-clip blocks, noise SD one and pulse peak amplitude three. No clipping.

## New archive test

Use the [4U network](https://doi.org/10.7914/d5w4-v395), station SJO03 hydrophone CDH. Choose all 24 hours on 1, 3, 5, 7, 8, 10 and 15 December 2022 UTC, the seven complete dates outside the source notebook’s medium-SNR exclusions. Use only verifiable continuous hours at 250 Hz, disclose gaps. Review within each UTC hour and omit the first minute to match the Stellwagen comparison. Use the same Antarctic sample, logistic and boosted trees with and without local differences as additional baselines. Timestamp ties use default_rng(20261216) permuted once in chronological eligible order.

Seal rankings before opening the Azores manual marks. Use all valid manual fin whale pulse intervals on the chosen dates with positive overlap with eligible audio. Keep the source team’s A/B inclusion rules where supplied in the processed all-SNR annotation table. Check UTC boundaries and remove exact duplicates. Do not treat unmarked intervals as known negatives. Report per-day stability and the random expectation. Use the preprint and the repository only as data sources. These periods were selected for high call density and are not a population survey.

The primary prospective question is whether at 10% the reversed ranking reaches at least **90% as many marks** as the forward ranking on the new archive, with the forward queue exceeding the random expectation. Also check how many of the exact forward marks remain in the reversed queue. This descriptive ratio is not an equivalence test or evidence of listener recognition. Report all four regions and both Casey observers separately. No claim that finding sounds backward through clip selection establishes the direction of animal calls.
