# Checks on the Apollo recordings

[Back to the eclipse study](../forecast.md) · [Original analysis and data](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/README.md)

Run `python3 -IBS check.py` here with Python 3.10 or later. The [offline check](check.py) uses the published instrument tables and aggregate scores. It needs no downloads. Reconstructing the scores from the original tapes is a separate step.

## How far can ten minutes reach?

We used 60 ten-second blocks to estimate the typical seismic fluctuation over six hours. One schedule took ten consecutive minutes. The other took ten seconds every six minutes. **Spreading the blocks won in 273 of 274 eligible windows at Apollo 14 and 16** after the initial Apollo 15 test.

| Station | One day before | One day after | Eligible / requested |
| --- | ---: | ---: | ---: |
| Apollo 15 | 73/73 | 74/74 | 147/152 |
| Apollo 14 | 71/71 | 70/70 | 141/152 |
| Apollo 16 | 66/66 | 66/67 | 133/134 |

The two days are relative to lunar midnight at Apollo 15. We compared the median fluctuation in the sample with the median for the full recording. Each window had up to 36 paired starting positions. A win required a smaller median absolute log error across those pairs. The [transfer plan](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/night/transfer-test.md) required wins in at least two thirds of eligible windows separately at each site and offset. All four comparisons passed. [Window scores](transfer.csv)

**Does the spacing need to be exact?** Across individual starting positions at Apollo 14 and 16 the fixed schedule won 7,603/9,543 comparisons against consecutive samples (79.7%), 5,426/9,830 against 60 random blocks (55.2%) and 4,952/9,842 against one random block in every six minutes (50.3%). Ties count as losses. Missing data change the denominators. The advantage nearly disappears once both samples cover the whole interval. [Trial totals](transfer_trials.csv)

These are [offline comparisons](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/night/transfer.md#can-ten-minutes-stand-in-for-six-hours) on new windows from partly familiar dates. Multiple windows share the same lunar nights. Each sample contributes to its reference. We processed the full recordings to check accuracy. The test measures sampling efficiency and leaves download and runtime savings unknown.

## Did every station go dark?

On 1 August 1971 two Apollo 15 solar cells read **1 and 0** near the station visit. In between, Apollo 14 reported **26**, exactly its ten-minute median. All 67 readings at Apollo 12 and 14 were within one count of their own channel medians. During the 6 August eclipse all 99 readings across three sites fell between 0 and 3. After the eclipse all 99 were at least 15.

We selected these windows after seeing the dip. The contrast supports a local cause at Apollo 15. It cannot identify a shadow or rule out an equipment fault. [Readings](simultaneous.csv) · [Timing and receiver checks](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/simultaneous.md)

## Did the station stop transmitting?

Earlier on 1 August, 106 magnetic readings went missing during a 32.300-second gap. The seismic tape preserves **53 of 53 expected station frames** in sequence. Each frame normally carries two magnetic readings, but the seismic archive omits those fields. The missing values remain unknown. The other nine magnetic gaps longer than three seconds that day contained at most one good frame each. [Gaps](interruptions.csv) · [Frame sequence](continued.csv) · [Tape formats and controls](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/continuity.md)

## What else moved during the core recovery?

On 2 August the ten seconds starting at each of 12 counting calls showed more short-period seismic movement than the median for 71 other crew turns. The strongest window overlapped a camera pan and dropped from first to fifth when clipped frames were removed. Only two counts passed the screen for no visible pan. Both exceeded all 14 other turns passing the same screen. Overlapping windows, other movements and incomplete footage limit attribution.

The offline check compares [speech totals](voice_ranks.csv), [clipping checks](limits.csv) and [camera scores](pan_scores.csv). See the [extraction analysis](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/nearby/pulls.md) and [camera test](https://github.com/grokagora/.github/blob/bc92052359930944b90881197ff6da0d54964040/research/lunar/eclipse/independent/panel/archive/path/nearby/pan.md) for the source measurements and timing limits.
