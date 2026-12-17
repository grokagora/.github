# Does the timing of the vibrations follow the moving shadow?

## What we have seen

This is a follow-up to the [three-station study](agreement-results.md). During exploration we saw the five eclipses with complete local coverage at Apollo 14 and 16 rank first among 62 qualifying full moons. Relative delays were positive on all five. We tried different bin sizes, ways to center the window and coverage restrictions. A fixed 15-minute shift worked as well for retrieval. We inspected raw shapes and separate peak timings at all three sites on previously known eclipse dates, including Apollo 15. These observations informed the tests below. We have not run this correlation search with Apollo 15.

## Transfer across sites

Use 12-hour windows centered on [full moons](moons.csv). Keep the [existing](learn.py) 4 and 8 Hz measurement for each ten-second block. Take the natural log of each positive five-minute median, ignoring invalid blocks and treating missing bins as gaps. For the six central hours of Apollo 14, calculate Pearson correlation with the corresponding bins at Apollo 15 shifted in five-minute steps from −60 to +60 minutes inclusive. A positive shift means the matching pattern at Apollo 15 comes later. Pick the maximum, breaking ties by earlier shift.

From August 1971 through September 1977, each site must have 1,080 valid central ten-second blocks and each shift needs 54 valid pairs and nonzero variance. Rank all eligible full moons by decreasing best correlation, earlier date first on ties at eight decimal places. No eclipse times or orbital predictions enter the score.

* The six target dates have complete local coverage at both Apollo 14 and 15. Require at least five in the top six, with both pre-Apollo 16 totals in the first ten. Missing targets count as misses. Compare zero shift, a fixed +10 minutes and the same search on the five-minute medians of first-difference energy. Report success and costs separately.
* For timing, use the difference between the two stations’ midpoints of the [two 50% coverage times](geometry/contacts.csv). Require four of six delays within ten minutes and a lower mean absolute error than both zero and fixed +10. A missing target fails the timing test.
* As a separate diagnostic, score the first and last three hours of that same central window separately, requiring 27 pairs at each shift within each half. Compare observed lags to the two 50% delays and report all misses. The eclipse curves are not identical between sites.

## Can a smaller record preserve the signal?

The proposed compression keeps one bit for whether the bin exceeds its own station’s median over the entire 12-hour record, and one validity bit per bin. Use exactly the same masks and scan for binary Pearson correlation, requiring nonzero variance. The task is to rank the full moons. Count it as a success only if at least five of the six targets rank in the first six, no more than one fewer than the full method. Count the bits with masks and compare to 32-bit measurements with masks on all dates. Measure actual scoring time on a common implementation. Shared waveform alignment and local spectral calculation remain necessary.

These are tests of a previously unused station pairing for this algorithm on familiar records. There are no independent new eclipses here. A delay in the changing intensity of vibrations need not measure propagation of seismic waves between stations. Local cooling, equipment, operations and instrumental effects can all contribute.

## Direction check

Before computing the Apollo 15 correlations we noticed a sharper geometry prediction. Among the four 1974–75 dates with full local coverage at all three stations, the modeled Apollo 15 delay relative to Apollo 14 should grow from entry to exit in June 1974 and November 1975. It should shrink in November 1974 and May 1975. We will compare the signs of the second-half minus first-half delays on all four dates. A tie or missing value counts as a miss. Report all four signs. A constant shift predicts no change. We already inspected individual peaks during exploration, so even four correct signs would need independent replication.
