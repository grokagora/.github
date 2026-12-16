# Can the order within a day be tested?

After the first 40-day test, one alternative remains. Thermal spectra can differ with the lunar time of day. A classification might look better across different dates even if it puts individual labels in the wrong order. Before accessing any of the new short-period waveforms, freeze this [second sample](paired.csv).

Take 1975–77 dates eligible under the [first exclusions](protocol.md) except the entire original 40-day sample. Use days with equal numbers of windows and labels. Keep time intervals ending before midnight. Require two nonoverlapping conflicts on the same UTC day, one that would change from Type 1 to 2, the other from 2 to 1. Choose the first qualifying pair by the two start times in chronological order. Select the 24 days with smallest SHA-256 digests of the ASCII YYYY-DDD date. No replacement.

Type 1 should have resonances at 4 and 8 Hz. Type 2 should have a 4 Hz resonance alone. Apply the same ATT, gap, frame and spectral method as in [the first test](protocol.md). The window peak levels are separate maxima of the two bands above daily medians. Compare the 4 Hz minus 8 Hz contrast within each day. Score one if the proposed Type 2 exceeds the proposed Type 1, zero for the reverse and half for a tie. Exclude both if either is unavailable or has insufficient coverage. With at least 20 usable pairs, a mean of at least 0.75 supports the rejoin, at most 0.25 supports the original, otherwise the result is inconclusive.

A pooled comparison of Type 1 against 3 was considered before counting eligible pairs. Only four dates had that kind of reversal. There were 50 such dates for Types 1 and 2 before excluding overlapping windows. No measured power informed the choice among these new dates.
