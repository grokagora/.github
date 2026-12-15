# Which waveform recurs near A7, A22 and A74?

Freeze this plan before looking at new scores or downloading the test records. The [older A7 work](../README.md) found strong Apollo 16 matches near some A74 starts. A22 and A74 often occur within days of A7. The question here is whether the timing hides distinct signals. Previous candidates are selected examples and cannot supply an independent discovery statistic.

## References and tests

Use three cataloged records for each source, deliberately excluding the original four A7 templates.

| Family | Reference 1 | Reference 2 | Reference 3 |
| --- | --- | --- | --- |
| A7 | 1976-073-1320 | 1976-102-1251 | 1976-294-0233 |
| A22 | 1975-249-1744 | 1975-304-2056 | 1976-048-0605 |
| A74 | 1976-184-2307 | 1976-211-2317 | 1977-064-0656 |

Use fresh Apollo 15 and 16 data on 15 dates selected from catalog entries in the same three groups. The main validation starts are listed below. No substitutions. Also score the other catalog starts on these days. Count entries with another numbered deep label or impact as negative controls if they lie over 30 minutes from every A7, A22 and A74 entry. Keep unassigned rows and duplicate-family starts separate.

| Family | Five fixed validation starts |
| --- | --- |
| A7 | 1975-277-1156, 1976-291-1000, 1976-347-2028, 1977-147-0745, 1977-229-1750 |
| A22 | 1976-076-1445, 1976-101-1830, 1976-265-0534, 1976-320-1145, 1976-348-1223 |
| A74 | 1975-114-0502, 1975-278-1118, 1976-077-0123, 1976-157-1135, 1976-267-1656 |

Test the following eight old alignments at their previously reported times in seconds from midnight. The November impact entry is a prior catalog identification. Any A7 evidence there could indicate an overlap.

| UTC day | Anchor (s) |
| --- | ---: |
| 1975-193 | 84218.750 |
| 1975-221 | 53355.500 |
| 1975-222 | 80763.125 |
| 1975-305 | 646.250 |
| 1975-331 | 13629.375 |
| 1975-358 | 10033.000 |
| 1975-359 | 64164.000 |
| 1976-020 | 45287.125 |

## Scoring and exclusions

* Reuse the clock correction, gap mask and velocity filter with the two horizontal channels from each of S15 and S16. This avoids assigning a correlation to a flat vertical. Reject either station if any required channel is constant or missing in the scored intervals. Do not mix in S12 or S14 for initial selection.
* At every query, correlate the 120–600 s interval with each reference, shifting the reference ±120 s at 8 Hz and maximizing the absolute mean over all four channels. Keep one common sign and lag. Test 660–1140 s at that exact signed lag, allowing no second search. Reject templates or query segments with gaps longer than two seconds. A reference needs the whole lag range for the early comparison and the requested late segment. Record station and joint means for each window.
* Score one reference by the lesser of the early and late joint correlations. For each family take its second-best reference. Require at least two usable records for every family. The best family must score at least 0.06 and beat the best single rival record. Its top two references must each have positive correlations at both stations in both windows. Otherwise abstain. A family must recover at least two of its five fresh controls with no erroneous assignment among the other ten fixed controls and at most one erroneous assignment among at least 20 eligible negatives before using its label on a candidate.
* Explore fresh unlisted peaks on the same 15 dates. For each reference use its unshifted 120–600 s interval as a sliding template. Require signed daily robust scores of at least 3.0 each on S15 and S16 and their sum divided by √2 at least 8. Use a common sign and a common sample time. Take up to three strongest eligible times on each date across all nine references, separated by at least 30 minutes and more than 30 minutes from every expanded catalog start. Apply the same two-window family rule. Freeze selected times, lags, signs and labels before any S12/S14 follow-up.
* Test a qualifying fresh unlisted time on S12 and S14 with the two winning reference lags and signs, applied to each station's horizontal channels. Use 120–600 s, no further lag adjustment. Require both mean station correlations positive, and the sum of those two means larger than the paired result at all but a plus-one fraction 0.05/45 of valid whole-second shifts within the date, excluding shifts within 1,200 s. Require 10,000 valid shifts. An absent station or unavailable reference fails. Report any catalog or short-period overlap before drawing conclusions. A time-shift comparison cannot prove independence of telemetry noise. If no time qualifies, skip further downloads.

These tests study only the named families. A positive diagnostic on an old time cannot reverse an earlier failure. No search here establishes a new lunar source, an exact location or priority over other analysts.
