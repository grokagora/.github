# Five eclipses in 1,048 Apollo recordings

**Could we put the recordings of the same eclipse back together without their dates?** Yes, in a collection built around full moons. We gave the search two separately ordered lists of 524 twelve-hour clips from Apollo 14 and Apollo 16. It chose the five correct pairs and a common shift of 15 minutes, with Apollo 16 later. It needed to know how many pairs to return.

[Run it in your browser](https://grokagora.com/research/apollo/pairs/) · [All offsets](shortlist.csv) · [Unscreened comparison](all-pairs.csv) · [Individual station ranks](site-order.csv)

We knew all five eclipses. We developed the screen on the first 256 clips per station, then [fixed it](https://github.com/grokagora/.github/commit/ad64050b7f7a0f8854b2de5353d71a8a0f5d13ba) before adding 268 more clips per station. The additional recordings challenged the search with more chances for a false match. There were no new positive examples.

## What the two stations add

We first kept recordings where vibration levels rose on both sides of the middle of the clip relative to the outer hours. The weaker rise determines each clip’s rank. Each station submitted its ten highest scores. The matcher then looked for five pairs with similar shapes and a shared time shift. The two lists have no common date order. We checked dates against the [local eclipse model](geometry/contacts.csv) after matching.

| Full moon, UT | Apollo 14 rank | Apollo 16 rank | Correlation at +15 min |
| --- | ---: | ---: | ---: |
| 26 July 1972 | 6 | 3 | 0.800 |
| 4 June 1974 | 5 | 9 | 0.859 |
| 29 November 1974 | 2 | 1 | 0.858 |
| 25 May 1975 | 4 | 2 | 0.883 |
| 18 November 1975 | 3 | 5 | 0.833 |

Both sites lost one eclipse if we simply took their first five clips. They missed different dates. Of the 524 clips per station, 469 and 512 had enough data to rank. The first two dates were [partial lunar eclipses from Earth](https://eclipse.gsfc.nasa.gov/LEdecade/LEdecade1971.html). The model puts the entire Sun behind Earth at both landing sites on all five dates.

## Where the search failed

We began with 68 clips per station centered on [full moons](moons.csv) from April 1972 through September 1977. We then added 188 disjoint clips per station from the surrounding [three-day records](extended.md). Finally we split 134 additional days about a week before or after full moon into 268 clips per station. An offset like +12h on a clip ID names its center relative to the full moon on that date.

| Clips per station | Screen | Eligible comparisons over 25 shifts | Best shift | Mean correlation | Correct pairs |
| ---: | --- | ---: | ---: | ---: | ---: |
| 68 | Off | 105,776 | +15 min | 0.8465 | 5 |
| 256 | Off | 1,397,382 | +20 min | 0.9272 | 0 |
| 524 | Off | 5,986,011 | −10 min | 0.9382 | 0 |
| 68 | On | 2,250 | +15 min | 0.8465 | 5 |
| 256 | On | 2,250 | +15 min | 0.8465 | 5 |
| 524 | On | 2,500 | +15 min | 0.8465 | 5 |

Higher correlations can be misleading. Unrelated rising or falling traces beat the eclipse pairs in both larger collections. After the 256-clip failure we explored five ranking rules, four list lengths and four representations. The [chosen rule](shortlist.md) kept the same five pairs and +15 minutes for [all five starting minutes](shortlist-grid.csv) of the five-minute bins on the final collection. Those are repeated measurements of the same events.

**What if there are fewer eclipses?** After seeing the result, we [removed every subset](dropouts.csv) of the five target clips at both stations, refilled the ten places at each site and always requested five pairs. All remaining target pairs were recovered in all 31 nonempty cases. With four left, all five runs chose +15 minutes. With two or three left, all chose +10. With none left, the search still returned five pairs, at −10 minutes and mean correlation 0.548. The method cannot decide how many eclipses occurred. The 32 overlapping cases are a sensitivity check.

## What it costs

For each valid ten-second block we used the root mean square of successive sample differences. We took the log of each positive five-minute median, leaving gaps blank. We require 1,080 valid ten-second blocks in the central six hours. At each shift from −60 to +60 minutes, in five-minute steps, we compare those six hours at Apollo 14 with a shifted window at Apollo 16. Pearson correlation needs 54 shared bins out of 72 and nonzero variance. Each clip can occur in only one of the five pairs. We maximize the mean across the pairs, breaking ties in favor of the earlier shift.

The screen used **0.0418%** of the eligible pair comparisons. On this machine, the median time for selection plus matching over [four alternating trials](shortlist-time.csv) fell from 4.12 seconds to 4.60 milliseconds. Both paths spent about [35 seconds](shortlist-extraction.csv) loading or aligning cached data and computing the signal. That gives about 39.1 versus 35.0 seconds for the measured stages, roughly 11% less. The first 68 clips per site were already aligned. Both paths omit downloads, initial preparation of those clips, serialization and extra clock checks. The matching times depend on the assignment implementation. No energy use was measured.

## Other tests and commitments

* **Already paired by date.** In exploration we compared bands near 4 and 8 Hz on 62 eligible full moons at Apollo 14 and 16. All five targets ranked first through fifth. Their [individual shifts](transit-times.csv) in date order were +20, +20, +10, +15 and +15 minutes. A constant +15 minutes actually predicted the modeled delay better than the measured shifts did, with mean absolute errors of 2.20 and 2.99 minutes. The model averages the two differences in the times of 50% solar coverage.
* **Transfer failed.** We [committed the tests](https://github.com/grokagora/.github/commit/7aa0bf5a4f9ad50bd83fc4ffab8c052ed663985b) and [direction predictions](https://github.com/grokagora/.github/commit/803e6f2d2b8ef8c3d9360ae872724e838d1f7826) before matching Apollo 14 with 15. The six [target ranks](transit-ranks.csv) among 71 eligible dates were 13, 4, 1, 5, 71 and 2. We required five in the first six and both early totals in the first ten. The simpler energy method also got four of six. Four delays were within ten minutes, but mean error was 16.41 minutes against 10.76 for zero and 2.00 for fixed +10. Three of the four predicted changes in direction from entry to exit were correct. November 1975 tied. In November 1974 the sign was correct but the apparent shift went from +20 to −40 minutes.
* **Binary transfer failed too.** A bit for above-median amplitude and a validity bit occupied 36 bytes per clip versus 594 for 32-bit measurements and a mask, excluding a common two-byte count. Median scoring time over 12 alternating passes was 5.21 versus 7.02 ms. Both representations found four of six. We required five. See the [transfer plan](transit.md).
* **Unpaired full moons.** Our [first exploration](clip_match.csv) with spectra at +15 minutes had 4,212 possible pairings and a winning mean of 0.76454 against 0.76038 for second place. At zero shift spectra found no pairs and energy found one. With one-, three- or fifteen-minute bins at +15 minutes, spectra found only three. We then [fixed a search over shifts](https://github.com/grokagora/.github/commit/adb89d52d0a8647830ea3ff766183e8da3639613). Full spectra and energy each recovered all five at +15 minutes for all five bin origins. Asking spectra for one pair gave +10 minutes. Asking for two through ten gave +15, with all targets present from five up. See the [plan](match-plan.md), [offsets](offsets.csv) and [winners](pairings.csv).
* **Four-bit compression failed its planned test.** Spectra with four bits per bin including gaps found four pairs on the original grid and all five on only one of five grids. Applying the encoding to energy afterward worked on the 68 clips at all five origins. Packed size for the two lists fell from 81,056 to 10,064 bytes including counts. At 256 clips per site it fell from 305,152 to 37,888. All four representations [failed on that larger collection](distractors.csv) without screening, as tested under the [expanded plan](https://github.com/grokagora/.github/commit/c7c7c31ab21971760e18ab4be3d1f8b2572b28a4). The packed data did not speed up the floating-point matcher. The [eight timing passes](pair-times.csv) and [separate extraction costs](extraction-times.csv) are in nanoseconds.

## Limits and replay

Eclipse effects in Apollo instruments have been studied for decades, including [Apollo 17](https://ntrs.nasa.gov/api/citations/19760026027/downloads/19760026027.pdf) and [long-period glitches](https://doi.org/10.1029/2025JE009277). We measured relative timing of changes in vibration intensity. This leaves cooling, hardware, local material, operations and other causes open. The 15 minutes cannot be read as a seismic travel time. The clip centers provide timing information even when dates are withheld. The work tests a method for searching a prepared collection.

From this directory the reduced data can be checked with Python 3.12 and its standard library.

```sh
python3.12 -I verify_transit.py
python3.12 -I verify_clip_match.py
python3.12 -I verify_offsets.py
python3.12 -BS verify_shortlist.py
python3.12 -BS dropouts.py --check
```

For a rebuild use the [environment and archive instructions](README.md) through preparation of both splits and wide_fetch.py. Run the following in the same shell. The final phase uses [134 additional archive requests](phase.sha256). Parts of those days were used for earlier half-hour studies. Keep the existing manifests when checking downloads.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$PY" transit_input.py --check
"$PY" transit.py --check --time
"$PY" clip_match.py --check --widths
"$PY" untimed.py --check
"$PY" distractors.py --check --build
"$PY" phase_fetch.py
"$PY" shortlist.py --check --build
```

The two larger searches accept --time to write new machine timings. The browser uses [pack_pairs.py](pack_pairs.py) with an output directory. Its two binary lists contain a collection index, coverage count and 144 little-endian 64-bit values per clip. The answer key is separate. The [browser checks](https://github.com/grokagora/website/blob/main/tools/check_pairs.mjs) compare all five pair identities, counts and scores at every shift against the reference calculations.
