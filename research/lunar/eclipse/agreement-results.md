# The four dates when three Apollo stations went dark

**Of 1,230 days with enough data, the four strongest common signals landed on the four eclipses that completely covered the Sun at all three sites.** All four peaks were within 24 minutes of maximum eclipse. This result is exploratory. We knew the dates, tried twelve alternatives and chose the one with the cleanest separation.

[Run it in your browser](https://grokagora.com/research/apollo/shadow/#archive) · [Daily scores](agreement.csv) · [All twelve comparisons](pooling.csv) · [Earlier test plan](agreement.md)

## Why try the quietest station?

The [original search](continuous-results.md) used two readings a minute and failed to put any total eclipse among the first ten days. In each of the top three false matches, Apollo 14 had zero median background and the score nearly saturated. Only one other station had usable data in each case.

We took the six existing measurements and required all three sites to have enough data at the same time. We tried the median and the minimum of the three scores. With the minimum, one quiet site can rule out a match. **The best result used full frequency measurements**, a more expensive input than the original pairs. At each station we used the square root of the summed squared Fourier amplitudes near 4 and 8 Hz in each ten-second block. The [code](learn.py) uses a Hann taper and includes frequencies within 0.3 Hz of either center. Each half hour contributes the median of its valid blocks.

For each possible midpoint on the UTC half hour, compare the central five hours of a 12-hour window with its outer six. With medians A and B the score is (A − B) / (A + B + 10⁻⁸). A station needs at least half the ten-second blocks in both the inner and outer six hours. We ranked each UTC day by the highest simultaneous minimum. Scores tied at eight decimals use the earlier time. In two cases the highest value persisted into the next half hour. A timestamp here identifies a grid point, not the physical onset of a signal.

| Rank | Day | Peak UTC | Weakest score | Difference from NASA maximum | Whole Moon |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | [29 Nov 1974](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1974Nov29T.pdf) | 15:30 | 0.25528 | +16m 38s | Total |
| 2 | [18 Nov 1975](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1975Nov18T.pdf) | 22:00 | 0.24812 | −23m 26s | Total |
| 3 | [4 Jun 1974](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1974Jun04P.pdf) | 22:00 | 0.19609 | −15m 59s | Partial |
| 4 | [25 May 1975](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1975May25T.pdf) | 06:00 | 0.18818 | +11m 59s | Total |
| 5 | 12 Nov 1975 | 04:00 | 0.16934 | — | No eclipse |

The [geometry calculation](geometry/README.md) predicts complete coverage of the Sun at Apollo 14, 15 and 16 during the June partial. A [1974 NASA report, page 153](https://www.lpi.usra.edu/lunar/documents/ALSEP_Performance_Summary_Reports_1974%20.pdf#page=153) records full darkness at all stations. These are the only four dates with complete coverage at all three sites in this interval. The scoring program gets no phase, contact times or eclipse labels.

## What changes the result?

* **Coverage.** Three stations qualified at 57,087 centers on 1,230 of 1,369 days. Requiring [at least two](two_sites.csv) gives 64,909 centers across all 1,369 days and moves the four dates to ranks 1, 2, 5 and 6. October 29 and May 7, 1976 become false matches. Both times Apollo 14 was missing from the score. Two eclipses with weaker local coverage, May 13 and November 6, 1976, were ineligible with three sites. April 4 and September 27, 1977 ranked 124th and 132nd.
* **Measurement.** With the same three stations, the minimum of first-difference energy gave ranks 1, 2, 3 and 5. The minimum of the original 51-sample pair scores gave 1, 5, 6 and 33. With the median of the full band scores the four dates were 3rd, 5th, 7th and 10th.
* **Cutoff.** We chose 0.18 in the gap between fourth and fifth. With all three sites, 0.165 admits another date and 0.19 drops May 1975. At 0.18 there are nine passing half hours on four dates. Counting nine independent events would be wrong.
* **Interpretation.** [Eclipse effects in Apollo data were already known](catalog/README.md). Heating of hardware or lunar material, electronic behavior and operations could all contribute. The three stations experienced the same eclipse. They give four examples in total. Choosing the rule after inspection prevents an honest estimate of detection accuracy on new eclipses.

## Could it reject earlier days?

We [published the cutoff and test before scoring this interval](https://github.com/grokagora/.github/commit/aed7178). From April 22, 1972 through December 31, 1973 no eclipse fully covered all three sites. We required at least 300 eligible days and predicted zero days at or above 0.18. We got **zero alarms on 618 eligible days**, with 27,715 eligible times. March 7, 1973 lacked enough coverage. We left the first and last six hours of each archive interval as context only.

| Rank | Highest earlier days | Peak UTC | Score |
| ---: | --- | --- | ---: |
| 1 | 23 Apr 1972 | 15:30 | 0.16934 |
| 2 | 26 Jul 1972 | 05:30 | 0.11714 |
| 3 | 10 Dec 1972 | 11:00 | 0.09272 |
| 4 | 22 Mar 1973 | 22:00 | 0.08596 |
| 5 | 12 Feb 1973 | 01:30 | 0.08379 |

[All earlier dates](background_early.csv) · [Earlier half hours](earlier.csv.gz) · [Source hashes](earlier.sha256)

The highest earlier window centered on the nearest grid time to the start of Apollo 16’s third moonwalk. [NASA’s timeline, page 246](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf#page=246) gives cabin depressurization at 15:25:28 GMT. The lunar station scores at the selected center were 0.177, 0.169 and 0.500 for Apollo 14, 15 and 16 respectively. We noticed this coincidence after ranking. The 12-hour window cannot identify a particular activity, and the weakest signal came from Apollo 15.

The original band settings used 21 full-moon clips in this period. Their 12-hour windows touched 33 dates. That leaves 585 eligible dates with no training clip on the date itself. Comparing the actual 12-hour peak windows with those clips, 597 did not overlap. The strongest earlier peak was among these. This checks additional background. **There were no new examples of eclipses that completely covered all three sites.** The result cannot tell us how often the method would find one.

## Two different partial eclipses

The July 26, 1972 partial ranked second on the earlier calendar. Its daily peak was at 05:30 UTC, 1 hour 45 minutes 39 seconds before [greatest eclipse](https://eclipse.gsfc.nasa.gov/LEplot/LEplot1951/LE1972Jul26P.pdf). It did not trigger an alarm. The [geometry](geometry/contacts.csv) puts the entire Sun behind Earth at Apollo 14 and 16. At Apollo 15, 16.3% of the solar disk remained visible even at maximum coverage.

For a separate descriptive check we supplied the eclipse times. At the nearest grid point to global maximum, 07:30 UTC, Apollo 14 and 16 scored 0.281 and 0.382. Apollo 15 scored −0.070. In June 1974, another globally partial eclipse, all three lost the entire Sun and all scored above 0.18. We had seen clips from both dates.

Across [all 13 eclipses in the two intervals](local_shadow.csv), 37 of 39 station measurements were usable at that grid point. Fourteen of 14 cases with complete local coverage cleared 0.18, as did one of 23 without it. The exception was Apollo 16 on December 10, 1973. Moving all centers half an hour earlier or later reduced the 14 matches to 11 in either direction. These observations share eclipses and include the events used to choose the cutoff. The comparison is exploratory and uses known times. It cannot validate the blind search.

## Reusing the rule

A minimum admits a simple shortcut. After checking coverage at all sites, calculate Apollo 14 first. If it falls below 0.18 the other two scores can never lift the minimum over the cutoff. Check Apollo 15 next, then Apollo 16 only for the remaining times. Cache each half hour so overlapping windows can share it. This guarantees the **same threshold decisions** as the full calculation. It does not produce a ranking of the discarded dates. The browser and the daily tables use the full calculation so readers can vary the cutoff.

The [count of station half hours](band_cost.csv) fell from 176,481 to 65,125 in 1974–77. On the earlier background we required at least a 50% reduction. We used **30,367 instead of 87,798**, 65.4% fewer, preserving every decision. The first station needed 29,266 half hours and the second 1,101. In the earlier interval no eligible time passed both of these tests, so the third needed no spectral data. Coverage checks still used all three.

We also timed a separate pass over the raw inputs in each period. Each six-day file was decoded, clock-corrected and masked once. Both readers then ran on the same aligned signals, in randomized order within each file. We compared decisions at every eligible time. The table shows seconds summed over files, including the final shorter file. The linked logs record nanoseconds.

| Interval | Shared | Full search | Staged search | Total full | Total staged | Saved overall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [1974–77](staged_late.csv) | 287.65 | 38.69 | 14.56 | 326.34 | 302.21 | 7.4% |
| [1972–73](staged_early.csv) | 132.08 | 19.45 | 6.91 | 151.53 | 139.00 | 8.3% |

The comparison covers a fixed threshold against evaluating all three spectra for the same eligible windows. It excludes network transfers, discovery costs and the time to prepare these reports. The full alternative here skips bins outside usable windows. The [earlier timing table](continuous-results.md) compared different measurements across the full interval. This is a single local run per period. The cost of reading and aligning data limits how much a faster search can save.

## Reproduce

The [independent verifier](verify_agreement.py) starts from the archived half-hour measurements. It uses a rolling window and standard-library medians to check every daily peak, all site scores, the coverage decisions, ranks and counts of required half hours. The browser has a separate implementation that reads 1,774,224 bytes, a one-byte block count and a little-endian 64-bit band measurement for each site and half hour of the later interval. It uses the same archived measurements. These checks do not independently recover station clocks or spectra.

~~~sh
python3.12 -IBS verify_agreement.py
python3.12 -IBS audit_agreement.py
python3.12 -BS local_shadow.py --check
python3.12 -IBS pack_bands.py bands.bin
~~~

For a waveform replay use the [continuous environment and archive instructions](continuous-results.md#reproduce). Allow 50 GB for both intervals including reserve. The remaining programs read the earlier archive and rerun both periods. The timing program checks full and staged decisions at every eligible center. Add its optional flag `--time` to replace the machine-specific timings in a separate checkout.

~~~sh
"$PY" earlier.py --check
"$PY" agreement.py --check
"$PY" staged.py
"$PY" staged.py --early
~~~
