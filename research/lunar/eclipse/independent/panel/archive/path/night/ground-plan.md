# Can an independent lunar array see the same changes?

The [Hadley test](between.md) found a February contrast in recorded 3–8 Hz power relative to 10–26.5 Hz. We know the Apollo 15 values. We will compare the original qualifying hours with a separate geophone array at Apollo 17. We inspected the [Caltech archive](https://data.caltech.edu/records/d7mk4-f8t44) file index and the event catalog format before this plan. No geophone waveforms entered it.

## A check for waves traveling through the ground

[Keil et al., figures 2 and 3](https://doi.org/10.1029/2024EA003742) describe arrivals near ±1.4 seconds between geophones 3 and 4 and a separate zero-lag peak of uncertain origin. Use those two geophones in the same nominal UTC hours as the 175 Hadley measurements wherever available between August 1976 and April 1977.

For each matched hour, compute phase-normalized cross-correlations in the 3–8 Hz band in short, non-overlapping segments. Reject gaps and constant traces. Require at least half an hour of usable pairs. Average within hour and then equally across hours. Compare RMS correlation at absolute lags 1.15–1.65 seconds with two equal-width regions centered at 2.4 and 3.4 seconds and with a time-shifted geophone control. Report both lag signs and zero separately. Check the peak on alternate lunar nights. A strong repeat at the known nonzero delay would support propagation at Apollo 17. It cannot identify a wave or its source at Apollo 15.

## Does the strength track Hadley?

Use the per-hour RMS of the correlation at the target lags and the geometric mean across the two geophones of their 3–8 to 10–26.5 Hz power ratios. Compare each with the Apollo 15 ratio across shared hours after removing a separate mean log level for each of the six times of night. Average residuals by lunar night. Report correlations with and without each single night, with control lags, and after removing a linear trend and the February cosine. Examine whether the relationship is also present within nights after removing each night's mean. If too few nights survive, state that. The array spans less than a year. A time trend can imitate a seasonal curve.

A shared time-dependent cause would be more credible if higher Hadley ratios predict stronger delayed waves across multiple nights, the relationship survives single-night omissions and the controls do worse. A null result cannot exclude ground motion local to Hadley. Geophones and a seismometer have different transfer functions, geometries, solar times and noise levels.
