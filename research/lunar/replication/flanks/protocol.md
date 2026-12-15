# Does the August match extend before and after the two selection intervals?

Record the following diagnostic after selecting the 9 August 1975 candidate. The same day and daily noise statistics have already been used. No new claim of independent detection follows from this test. Only the four training events were used to inspect correlation as a function of time and choose new intervals. The original code evaluates shifted windows throughout each day. There is no completely untouched holdout.

## Time and channels

Use the [previously fixed times and signs](../earlier/picks.csv) for 75 candidates including 1975-221 at 53,355.500 s UTC. Do not shift them or adjust polarity. Build channel templates from the [four training events](../signal_a7.py) with their original [delays](../alignment.csv). Use the same ATT clock alignment, filter, normalization, clipping and data masks. Stack unit-normalized, centered components separately over each new interval and normalize the sum. Require all components in every specified station. Use only the three mid-period components per station. Leave Apollo 14 out of the decision because of the short-period flag.

* Leading interval, 15 to 75 seconds after the anchor at stations 15 and 16. The four reference traces begin agreeing here before the other two stations. This interval ends 45 seconds before the first search window.
* Trailing interval, 1,200 to 1,740 seconds after the anchor at stations 12, 15 and 16. The reference traces remain coherent through much of this interval. It starts 60 seconds after the previously tested coda.

Neither interval overlaps the original 120–600 or 660–1,140 second window, even allowing 20 seconds of filter support on both sides. Alignment and clipping still share information. The differences in timing are motivated by the station-dependent arrivals in [Table 1](https://doi.org/10.1029/2004JE002332), not a claim to have picked a physical onset or origin time. For context also report the pre-event interval −180 to −120 seconds at stations 15 and 16, processed identically.

## Comparison

For each time compute the average channel correlation at each station. Subtract the median over usable offsets on that day and divide by 1.4826 times the median absolute deviation. Take the signed sum of the station scores divided by the square root of the number of stations. Compare with every usable time shifted by a whole number of seconds on the same UTC day, keeping the fractional second and sign, excluding shifts of less than 2,400 seconds. Record the count at least as large and use (1 + count)/(1 + valid shifts). Require 10,000 valid comparisons per interval. No wrapping across midnight.

The single primary question concerns 9 August at the fixed 14:49:15.5 alignment. Require both intervals in the highest 1% at their own shifts, with both leading station scores positive and at least two of three trailing station scores positive. A pre-event score in the highest 1% flags a possible systematic and prevents a clean pass. Insufficient coverage is inconclusive. Require at least three of the eight [known A7 controls](../controls.csv) to meet the full rule at their recorded screening times, counting missing alignments as failures. Show all the other 74 candidate results as diagnostics. Do not infer new events from them, multiply tail fractions, or interpret time shifts as independent samples.
