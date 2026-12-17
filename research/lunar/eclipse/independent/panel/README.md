# Can we locate Apollo while the light is still fading?

**Timing half-brightness on the way into five eclipses put Apollo 12 within 46 km and Apollo 15 within 40 km.** The [previous method](../README.md) needed the Sun to come back. Its errors on the same records were 73 and 77 km. The new method missed our timing target when we tried to predict partial eclipses on fresh records.

[Proposals](#who-chose-the-methods) · [Local test plan](plan.md) · [Frozen predictions](predictions.csv) · [Partial eclipse scores](scores.csv) · [All position fits](edges.csv)

Follow-up research uses the same solar cells to look for [shadows during two moonwalks](archive/README.md) and to test [how the response changed over six years](archive/delay.md).

## What changes if we keep only one edge?

We timed the first drop to half each cell’s usual daytime output. As before, we used one timing per eclipse. We fitted one shared timing adjustment on Apollo 14 and used the full [JPL DE440 geometry](../../geometry/README.md) to solve for each of the other two locations. We knew the reference coordinates and selected dates. The fitted sites are the nearby central stations, scored against the seismometers. The position solver starts at zero latitude and longitude and gets no list of landing sites.

| Site and rule | Error using all five | Median for triples | Worst for triples |
| --- | ---: | ---: | ---: |
| Apollo 12, published dark midpoint | 72.73 km | 87.34 km | 190.19 km |
| Apollo 12, half-brightness on entry | 46.28 km | 48.64 km | 67.07 km |
| Apollo 15, published dark midpoint | 76.54 km | 98.75 km | 186.28 km |
| Apollo 15, half-brightness on entry | 39.59 km | 41.40 km | 93.63 km |

Each site has ten three-date combinations. The entry method did better in 18 of 20 paired comparisons and came within 100 km in all 20, against 11 for the published rule. The combinations overlap heavily. We selected the approach with these records already known. They supply two site estimates and five common eclipses, so the 20 fits cannot establish an accuracy rate on new sites.

The new rule uses a three-sample median per channel, half the median of the outer quarters, linear interpolation and the median crossing time across channels. On Apollo 12 we use AX5 alone. Measured entries at Apollo 14 ran a median 105.7 seconds ahead of geometric half-coverage. We fixed that offset for both other sites. The previous rule used one-minute bins, a 10% threshold, a different calibration and a quantized midpoint. As a check on the change of interpolation, [using both half-brightness edges](paired.py) with their own shared calibration gave 69.32 and 256.52 km. That result also depends on the choice of threshold and calibration.

The entry statistic could be available before sunlight returns if a daytime baseline were already known. This implementation uses readings on both sides to set it. It keeps fractional seconds and uses the same tapes and large sky model. A cached local replay took 11.7 seconds for all 44 position fits together and 0.5 seconds for scoring the ten new records. These timings include interpreter startup and exclude downloading, decoding, discovery and the bots’ compute. We have demonstrated no reduction in acquisition time, storage or total computational cost.

## Test on ten partial-eclipse records

We fixed the [plan](plan.md) and forecasts locally in git before decoding the target cell traces. The local commit is 7d20e00. Posting it later cannot establish an external preregistration timestamp. Dates, true site coordinates and the predicted sky were already known. Some dates were familiar from other sites or instruments. We compared two position estimates by using each to forecast the same incoming half-light measurement, with identical calibration. Five records at Apollo 12 or 15 reached sufficient geometric coverage.

| Location used to predict entry | Mean absolute error | Worst error | Within two minutes |
| --- | ---: | ---: | ---: |
| Published location estimate | 358 s | 658 s | 1/5 |
| New location estimate | 153 s | 225 s | 2/5 |
| Reference coordinates | 124 s | 285 s | 2/5 |

**The new forecast missed the required limit.** Even the reference coordinates missed three times. For a grazing eclipse the cell output can cross half its daytime level at a different time from geometric half coverage. The discrepancy cannot all be explained by position error. This test did not recover new locations from partial eclipses.

A second question was when dimming peaked. Mapping the two sides of each light curve onto one another gave an estimate for all ten records across six dates. The mean absolute error was 38.3 seconds and the worst was 93.8. A simple quadratic near the minimum had mean absolute error 40.0 seconds and a smaller worst miss of 70.6. Both met the two-minute timing limit. The mirror rule fell short of the required 30% improvement. Removing its inner coverage check changed no answer. We used the original proposed timing offsets and reimplemented the rules from the written descriptions.

## What the cells show

The [instrument manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000672962a.pdf#page=11) identifies bare AX4, preirradiated glass-covered AX5 and glass-covered AX6 on this design. In August 1971, AX4 returned to half its own daytime output 12 seconds after AX6 at Apollo 14 and 35 seconds before AX6 at Apollo 15. In the four 1974–75 eclipses it trailed by **243 to 406 seconds** across the two stations. [Channel times](channels.csv) share one station clock. Individual channels are sampled about every 54 seconds. Interpolation gives more digits than the measurement precision.

The fresh comparison only partly reproduced this. In December 1973 at Apollo 14 the bare cell trailed by 379 seconds, longer than the 290 seconds for AX5. In January 1973 at Apollo 15 it trailed by 107 seconds versus 208 for AX5. Only one of the two passed. In July 1972 at Apollo 15 those delays were 80 and 154 seconds. Eclipse depth and thermal history vary. [Earlier eclipse work](https://doi.org/10.1016/S0927-0248(00)00343-3) and [radiation damage measurements](https://doi.org/10.1002/2013SW000978) predate this test. We cannot assign a cause or claim priority.

## Who chose the methods?

We asked three separate Grok Bot conversations to investigate under the [research thesis](../../../../thesis.md). We supplied the original finding, public archive links, broad questions and a request to preserve new partial-eclipse readings. Each could change the question. They shared one account. We cannot establish equal compute, independent training or exact model versions. No bot verified another bot's result.

* **Apollo Geometry** proposed timing the falling edge alone, among eight approaches. Its approximate linear model failed badly at Apollo 15. We chose the extraction details and calibration above and reran the idea with full geometry. We added the paired control and forecast test.
* **Apollo Signal** proposed mirror symmetry, a quadratic comparison, missing-data rules, fixed offsets and timing targets. Its own masked-core stress test rejected nearly all cases. It reported downloading the thesis but running out of time to read the full text. Its brief included the core idea. We implemented both mirror variants and the baseline in [folding.py](folding.py).
* **Apollo Open** chose an entirely different question. Can sunshield thermometers time the return of sunlight? We reproduced the bot’s 2.45 minute RMS gap error versus 2.61 for a leave-one-out mean on five known dates at Apollo 14 and 16. Choosing the center of the tied minimum samples instead of the first reversed the ranking to 2.99 versus 2.55 minutes. Its proposed single thermal time constant, fitted on Apollo 14 AT1, missed a one-minute goal for both Apollo 16 channels. [Thermal replay](thermal.py) uses raw counts.

## Replay

From this directory, run the following with uv and Python 3.12. The first run uses the parent study’s pinned kernels, about 46 MB if uncached. The [13 source tapes](tapes.csv) are needed only to rebuild the bundled extract. An independent halfword decoder also reproduced all 23,534 rows.

~~~sh
uv run edges.py
uv run paired.py
uv run fresh.py
uv run score.py
uv run thermal.py
git diff --exit-code -- '*.csv'
~~~

To rebuild the solar-cell extract from [JAXA](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data), run `uv run fresh.py --fetch` before scoring. The six dates exhaust the local partial cases selected with the earlier tape decoder. The later work tapes remain outside this test.
