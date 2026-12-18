# Can a seasonal curve learned on one side of midnight predict the other side?

Retrospective test. The 76 Apollo 15 nights, the ±4-day replay, the midnight and single-offset forecasts, and the ±1 and 2 day monthly-alias test have already been examined. These are new fits to the same observations. The analysis below was specified locally before running the crossover fits.

## Why cross midnight?

A fixed 27.32166-day or reverse monthly oscillation can look like a year when sampled once per lunar night. Its phase should rotate substantially between measurements taken several days before and several days after local midnight. An annual oscillation changes very little over those days. A 354.367-day cycle is a much closer calendar rival. The primary comparison transfers the phase and amplitude of the repeating change from early hours to late ones, and vice versa. It does not use a midnight reading.

## Frozen calculation

Use one-hour log medians of first-difference RMS after rejecting ten-second blocks with jumps over eight counts, requiring 180 accepted blocks. Take the seven available offsets on each side at 1, 2, 3, 3.5, 4, 4.5 and 5 Earth days from local midnight in dial.csv and minute.csv. Use every night with at least four eligible hours on each side. Split by the year of local midnight, train through 1974 and evaluate 1975–77. As a sensitivity, repeat using only nights with all 14 hours in both training and evaluation. Use no other quality cuts.

For each direction fit one shared cosine and sine coefficient on the source side with an intercept per signed offset and the actual UTC center of each hour. Each night gets equal total weight within that side. Use periods of 365.2422 days, 354.367 days, 27.32166 days and the reverse alias given by 1 / (1 / 29.530588 − 1 / 365.2422). Transfer both coefficients unchanged to the other side. Only the target intercept per offset may be fitted there, using the weighted mean of training log readings minus the transferred seasonal signal. A flat forecast uses only the weighted offset means. No adjustment of any kind on the test dates.

Primary error is the square root of the mean of the per-night mean squared log errors. Give each side equal weight within a night, and every eligible hour equal weight within a side. Report both directions separately and pooled. A common annual curve should beat the flat and both monthly models in the pooled comparison and both directions. Report the 354.367-day comparison even if it wins. As a diagnostic on each side, average the signed errors within night before squaring to see whether the conclusion holds for the night as a whole.

For each comparator report the difference in per-night squared loss versus the annual curve, per-night wins and the central 95% resampling range of the mean difference. Resample whole nights jointly for both sides in circular consecutive blocks of three, 10,000 draws with seed 1504. Keep fits fixed. This measures sensitivity to the later sequence only. Repeat the main analysis omitting each individual calendar year, refitting if an early year is removed. Also report annual fitted phase and high-to-low percent changes by side separately in each epoch and on all dates. Fit the later data only for this descriptive check.

Failure of a constant-amplitude oscillation does not establish a physical cause or exclude mixtures, amplitude changes, a seasonal instrument response or a different period. An unambiguous resolution of 354.367 against 365.2422 days would require more cycles.
