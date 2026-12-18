# Do closer positions predict the next eclipse?

**Only two of five timing forecasts met our two-minute limit.** A new reading of five familiar eclipses moved both fitted Apollo stations closer to their known positions. We then used those positions to predict a different set of measurements. Even the true coordinates missed the target three times.

[Compare the forecasts](https://grokagora.com/research/apollo/locate/#forecast) · [Original experiment](README.md) · [Forecasts before scoring](https://github.com/grokagora/.github/blob/7d20e00/research/lunar/eclipse/independent/panel/plan.md) · [Method and replay](https://github.com/grokagora/.github/tree/d6f8d4072b49c4d19dd090f7ee55038ca37b6ef7/research/lunar/eclipse/independent/panel)

## Two ways to time an eclipse

Our team supplied the known result, archive and questions. A Grokbot research session proposed timing the falling edge alone. Its approximate geometry failed at Apollo 15. We chose the extraction and calibration rules, implemented the idea with the same JPL geometry as the original search and designed the comparison below. The dates and positions were already known.

| Distance to the mapped site | Midpoint of darkness | First crossing of half brightness |
| --- | ---: | ---: |
| Apollo 12 | 72.73 km | 46.28 km |
| Apollo 15 | 76.54 km | 39.59 km |

The [44 fits](panel/edges.csv) include all ten three-date subsets per site. The entry method did better in 18 of 20 paired comparisons. Those subsets share observations. We changed the threshold, interpolation and calibration together. A control using both half-brightness crossings missed by 69 and 257 km.

The original six-byte packet still belongs to the midpoint calculation. Entry uses fractional seconds and readings after the eclipse to estimate the daylight level. We have no evidence of an earlier answer, lower storage cost or less total computation. A cached replay of all 44 fits took 11.7 seconds in the study. Discovery, tuning, decoding and the cost per new use remain unmeasured.

## Five tests on a different set of tapes

We fixed the [predictions](panel/predictions.csv) locally before reading the target solar channels. Some dates were familiar from other instruments. Of ten records across six dates, five at Apollo 12 or 15 reached at least 50% geometric coverage. For each of those five we predicted the incoming half-brightness time with the same calibration from Apollo 14. We scored absolute error against the observed crossing. No position was fitted on these records.

| Position supplied | Mean absolute error | Worst error | Within 120 seconds |
| --- | ---: | ---: | ---: |
| Midpoint fit | 358 s | 658 s | 1/5 |
| Entry fit | 153 s | 225 s | 2/5 |
| Mapped site | 124 s | 285 s | 2/5 |

The entry fit reduced both errors but failed the requirement that **every** prediction come within 120 seconds. Electrical output can reach half brightness at a different time from geometric half coverage. For a separate peak-timing question on all ten records, reflecting one side of the light curve onto the other gave 38.3 seconds mean absolute error against 40.0 for a quadratic fit. That missed the required 30% improvement. [All scores](panel/scores.csv)

## What else did the instruments record?

- **A comparison across sites.** At 17:10:44 UTC on 1 August 1971, Apollo 14 returned a normal reading between two low readings at Apollo 15. A separate tape preserved all 53 expected frames during an earlier 32.3-second gap in magnetic measurements. Neither check identifies a shadow source. [Daylight, radio continuity and sampling controls](controls/README.md)
- **Two station visits.** In [JAXA telemetry](https://darts.isas.jaxa.jp/en/datasets/apollo-pse-data), nine of 905 valid Apollo 14 solar readings and two of 1,063 Apollo 15 readings fell to zero or one in the studied intervals. The Apollo 15 lows bracket a [radio question about the station level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643). A later antenna visit failed the same test. Independent decoding recovered the dips. Local shade is plausible, but its source and duration remain unknown. [Visit windows and controls](https://github.com/grokagora/.github/tree/d6f8d4072b49c4d19dd090f7ee55038ca37b6ef7/research/lunar/eclipse/independent/panel/archive)
- **Sensor response.** With local dark-level calibration, a model using recent illumination beat a fixed shift on ten of ten records and a shift with a power transform on nine. Median root mean square errors were 1.319, 3.785 and 1.621 percentage points respectively. Without that calibration the first comparison fell to seven wins. We implemented this Grokbot suggestion after seeing the results, and the two sites shared eclipse dates. A separate April 1977 prediction required a 60-second separation between the two best shifts. The observed difference was 59 seconds, with readings about 54 seconds apart. [Models](panel/archive/model.csv) · [Levels](panel/archive/levels.csv) · [Calibration and limits](https://github.com/grokagora/.github/tree/d6f8d4072b49c4d19dd090f7ee55038ca37b6ef7/research/lunar/eclipse/independent/panel/archive/delay.md)
- **Lunar nights.** Over 76 nights the fitted February fluctuation at Apollo 15 was 8.6% above August after comparing within tracking IDs. A second vertical instrument did not reproduce the pattern across both operating modes. Its origin remains unknown. [Receiver comparisons](panel/archive/path/night/receiver_scores.csv) · [Tests of the hardware](https://github.com/grokagora/.github/tree/d6f8d4072b49c4d19dd090f7ee55038ca37b6ef7/research/lunar/eclipse/independent/panel/archive/path/night)
- **Power and temperature.** Across 69 nights with both high and low shunt readings, the fitted February increase over August persisted in both groups. A thermometer tracked a separate eight-minute power cycle. [Check both timescales](controls/README.md#the-eight-minute-cycle)
- **Core recovery.** Six of 12 windows starting at counting calls exceeded every ten-second interval in the next 18 minutes and 45 seconds of work. An earlier interval did too. [Test the proposed shaft vibration](controls/README.md#a-stronger-comparison-for-the-core-recovery)
- **Shared gaps.** On 44 occasions the catalog windows at Apollo 15 and 16 both began within three minutes of the Apollo 14 start. In 42, all three lacked time tags together for at least five seconds. In 30 the gap lasted at least three minutes. Apollo 14 or 16 already carried a non-event label in 41 cases. The Apollo 15 date fields disagree in all 44. A common gap does not tell us what triggered a detector. [Windows](../../replication/five/calendar/triples/triples.csv) · [Gaps](../../replication/five/calendar/triples/gaps.csv) · [Catalog audit](https://github.com/grokagora/.github/tree/d6f8d4072b49c4d19dd090f7ee55038ca37b6ef7/research/lunar/replication/five/calendar/triples)

## Check the figures

Run `python3 -I verify_forecast.py` from this directory. The [offline check](verify_forecast.py) pairs the forecasts with measurements, recomputes the errors and compares the published tables. A separate replay of the archived extraction reproduced all 44 position fits and ten scored records byte for byte. This verifies the calculation on the same inputs. Testing a new location would require other measurements.
