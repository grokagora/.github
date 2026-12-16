# Can the other Apollo catalogs predict which labels fit the window lengths?

## Evidence already inspected

This test follows the waveform and date studies. We know the outcomes on 39 dates and 24 pairs, including the timing and duration breakdown of the latter. We have seen example lengths, class totals at the comparison sites, date agreement and the absence of coincident Type 7 windows across the three files for the proposed S15 set. We have not calculated the distribution of duration by class at Apollo 14 or 16 or scored the full proposed assignments using duration.

The three files come from the same [release](https://doi.org/10.5281/zenodo.8373651). All 10,822 timed rows at Apollo 14 and 8,079 at Apollo 16 have matching date fields. Only Apollo 15 has conflicts. This test checks whether the patterns in window lengths by class transfer between stations in that release. Window lengths may reflect how a person selected a time span. They are not independent physical measurements.

## Lock before measuring

Use all the unchanged numbered rows from each station. Train separate tables using only Apollo 14 or only Apollo 16. For each Type count durations in integer minutes from the Start and End fields. Pool 60 minutes and longer in one bin and keep zero as its own bin. With one added count per bin, estimate the frequency of each duration conditional on Type. Ignore any comparison for which either class has fewer than 20 training rows at that station. Do not use class prevalence, calendar date, lunar phase or spectral information as a predictor.

* For every one of the 6,221 proposed Type changes, compare its two predicted duration frequencies at the observed length. Record wins, ties and losses for each station separately. A tie counts half. Give class pair counts as well. This test compares the existing and proposed assignments.
* To test order within days, use the days with equal numbers of labels and windows. Keep days with at least two entries, at least two distinct Types, and every Type represented at least 20 times in this training station. Calculate the score as the product of the duration frequencies for the proposed assignment. Compare it with every nonzero circular shift of that day's proposed labels, keeping lengths fixed. These permutations preserve each day's class counts. Score each day by the fraction of alternatives beaten with ties worth half. Average across days with equal day weights.
* Call this evidence for the proposed assignment only if **each station** gives at least 60% on changed rows with at least 1,000 eligible changes and at least 60% against same-day shifts on at least 100 days. Call a result at or below 40% on both comparisons at both sites evidence against. Otherwise report an inconclusive outcome. Exact integer products allow ties without rounding. Report even a failure. The comparisons share recordings and a cataloging procedure. The percentages do not estimate individual classification accuracy.
