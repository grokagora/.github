# Which label follows the signal?

The [S15 short-period catalog](https://doi.org/10.5281/zenodo.8373651) has two different sequences of dates. Start and End are one sorted list. YYYY and DOY form another. They frequently disagree within a row. A proposed alignment pairs entries of the same rank within each day when both lists have equal numbers of entries. Keep Type attached to the YYYY and DOY row and keep both timestamps together. The day ranks alone determine this proposed pairing.

This test follows exploratory checks of date counts and published shallow-event times. Freeze [40 disagreement windows](sample.csv) before reading their short-period traces. The [classification paper, section 4](https://doi.org/10.1029/2023JE008153) defines Type 2 by a resonance near 4 Hz, Type 3 near 8 Hz and Type 1 near both. Only opposite 2 and 3 predictions are tested. Either class can occur amid other signals. The paper classified windows by inspection, not by the automatic rule below.

## Selection

Use 1975–77. Skip dates in the short-period [station tests](../short/matches.csv) or [discovery scan](../short/coverage.csv) and also 1975-221, 1976-071, 1977-118 and 1977-146 through 153. For each eligible day take its earliest Type 2 versus 3 conflict ending before midnight. For each proposed class take the 20 dates with smallest SHA-256 digests of the ASCII YYYY-DDD date. No replacement.

## Primary test

Use the S15 SHZ and ATT day files from NASA PDS. Correct the clock by interpolation of valid ATT offsets. Interpolate counts onto a 53 Hz UTC grid, excluding ten-second frames affected by gaps over 0.1 s in the valid SHZ sequence or missing endpoints. Use nonoverlapping ten-second Hann periodograms on UTC multiples of ten seconds and sum power in 3.7–4.3 and 7.7–8.3 Hz separately, including endpoints. Normalize each band by its median valid frame power on that day. Require at least half the day's frames and half the frames in a window. Skip an unavailable date and list it.

For each window, subtract the maximum 8 Hz level in decibels from the maximum 4 Hz level. The maxima can fall at different times. Higher scores should favor Type 2. Compare all proposed Type 2 scores to all proposed Type 3 scores, crediting a tie as half a win. Require at least 16 usable dates per class. A win fraction at least 0.75 supports the date-rank rejoin on this test. A fraction at most 0.25 supports the original rows. Other outcomes are inconclusive. The two win fractions are complementary by design. This test cannot validate every pairing or attribute a signal to an individual source.
