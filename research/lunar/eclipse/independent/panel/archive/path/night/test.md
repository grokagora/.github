# Can the annual pattern predict earlier lunar nights?

Grok Signal found a roughly annual modulation in Apollo 15 short-period data after removing the average lunar-day curve. Our first checks of the April 1972 to September 1977 summaries find a stronger pattern at night with a broad maximum around February. Those summaries use the clock channel and linear interpolation to 53 Hz. Their column named energy is a median of root mean square differences. It measures the recorded signal in digital units, without calibration to ground motion.

For an earlier time test take **every** local midnight at the Apollo 15 seismometer from August 1971 through 21 April 1972. We have worked with selected 1971–72 waveforms before, including astronaut activities and full moons. We have not run this analysis on the earlier nights. Use DE440 to choose the nearest UTC hour at minimum solar altitude. Get six hours of raw SHZ centered there. Score the same windows through September 1977 as a check on the effect of interpolation.

Compute the median of the root mean square first differences in consecutive 530-sample blocks from native, uninterpolated traces. Exclude blocks containing missing samples (−1) or constant output. Require at least 1,080 usable blocks per night. Use each night once and show missing nights. Before reading these segments we predict that February-centered annual cosine values (maximum February 1, 365.2422 days) correlate positively with the log of this statistic in the earlier segment. Also compare the January–March 1972 and August–October 1971 medians. Require at least six nights overall and at least two per group. No tuning of phase or replacements. Report the same correlation separately in the development interval (April 22, 1972 through 1974) and later interval (1975 onward).

We can only test the rising part of one cycle in the earlier data. A gain change or monotonic drift could mimic it. Agreement on raw counts would weaken a clock-interpolation explanation, leaving electronics and telemetry as alternatives to lunar motion.

## Format amendment before any usable score

The complete-block rule yielded zero usable blocks in every recording retrieved so far, including all nine early nights. In the first two traces there are repeated −1 fillers spaced alternately five and eleven samples apart. The requirement for all 530 values is incompatible with these data. We inspected the beginning of each trace to identify the pattern. No amplitude summary was available.

Retain the original empty results. For a second analysis take differences only between adjacent valid samples in the original sequence. A block with that regular filler pattern supplies about 397 of the 529 possible differences. Require at least 390, plus nonzero RMS. No joining across gaps, clock corrections or interpolation. Keep all other dates and thresholds unchanged.
