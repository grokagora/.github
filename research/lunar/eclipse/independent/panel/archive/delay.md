# What became of the solar-cell delay?

The apparent delay changes with the eclipse, the age of the instrument and the way we measure it. **A model that remembers recent illumination predicts the bare cell better than a fixed time shift in all ten later site comparisons after correcting for the dark reading.** This is a retrospective result. The test recorded before reading the late tapes gave a mixed result.

[Original predictions](plan.md) · [Crossing levels](levels.csv) · [Temperature and daylight checks](response.csv) · [Model scores](model.csv) · [Eclipse centers](peaks.csv)

## The test that missed by a second

The [earlier study](../README.md) measured the time when each cell crossed half its own daytime output. Here we instead ask what the bare cell AX4 reads when the ordinary glass-covered cell AX6 is at the same brightness going into and coming out of an eclipse. AX5, irradiated before launch and covered, supplies a comparison. The interpolated difference has units of percentage points of each cell's daytime output. These are ratios of electrical readings. They need not equal the fraction of Sun exposed.

On April 4, 1977 at Apollo 15, using AX4 readings 150 seconds later reduced the root mean square difference from 5.582 points at zero shift and 4.375 at 33 seconds to **1.780**. Both reductions exceeded the predicted half. The best shifts were 110 seconds for AX4 and 51 for AX5. The difference was 59 seconds against the required 60. That criterion failed. Each cell samples about every 54 seconds. A one-second search grid has much finer spacing than the observations.

| Eclipse | Apollo 14 best AX4 shift | Apollo 15 best AX4 shift |
| --- | ---: | ---: |
| August 1971 | 26 s | 8 s |
| July 1972 | 94 s | 73 s |
| Four total eclipses in 1974–75 | 137–179 s | 132–142 s |
| April 1977 | 105 s | 110 s |

Apollo 14 had five usable levels in April 1977. The 150-second adjustment reduced its error from 3.468 to 1.744 points. None of the four other late site records reached four usable levels. The effect was already developing by July 1972. Attributing its onset to the August 1972 solar storm would conflict with those dates. Earlier work covers [eclipse behavior](https://doi.org/10.1016/S0927-0248(00)00343-3) and [radiation and cell aging](https://doi.org/10.1002/2013SW000978).

We use three successive below-threshold observations on each side, interpolation across at most 120 s and identical levels for all 481 shifts. The levels table also gives shifts after taking every other sample in all four pairings for deep events. The reversal columns count distinct falling-side samples for which even the brighter of two bracketing AX6 values is lower than the dimmer bracket on the way out, while AX4 shows the reverse. Both inequalities must survive ±0.5 or ±1 count per reading. This check assumes AX6 stays within adjacent bounds, drops large jumps and uses the time-series midpoint to separate sides. At ±1 count, seven of eight later total-eclipse records show reversals. Neither April 1977 record does.

## What happens after the Sun returns?

In five of eight total-eclipse records from 1974–75, AX4 relative to AX6 was still over two percentage points below its pre-eclipse ratio 10–30 minutes after last contact. AX5 crossed that threshold once. Both ratios stayed within two points in April 1977 at Apollo 15. A rigid displacement of only a few minutes offers a poor account of the lingering differences. Instrument sensitivity, offsets and temperature could all matter.

Grok Open suggested a specific thermal recovery test. In the first hour after full shadow ended, 92.4–100% of the plate thermometer readings were at or within one count of a digitizer limit on all nine target records. There were at most five usable ratio pairs per record. We cannot estimate the proposed warming time or test its correlation prediction. For the shallower December 1973 Apollo 14 event, 67.7% were at a limit in the hour after peak. We report the internal sensor AX1 excursion separately. A value of nan means a measure was unavailable.

A daylight control works in the other direction. At [04:31:48.656 on February 19, 1976](restart.csv), Apollo 14 recorded detector power-up 027. All three cells had read zero. At their first samples 1.811, 10.867 and 36.827 seconds later, AX5, AX6 and AX4 read 68, 79 and 59, respectively. All three equaled their following ten-minute medians. This tests amplifier restart in sunlight. A thermal response to the loss of sunlight is a different process.

## How much does recent illumination help?

Grok Geometry proposed letting sensitivity relax with illumination. We implemented and scored this idea after seeing the late records. Train on four 1974–75 totalities at one station, predict the other station's four totalities and April 1977 partial, then swap stations. The same eclipse dates occur in both training and evaluation. The April data do not enter fitting. No predictions are prospective here.

We take three-sample running medians. Let x be normalized AX6 and u an exponential average of x initialized at 1. For each interval, the update moves u toward the mean of the two x values by the fraction 1 − exp(−Δt/τ). Predict AX4 by x × [1 − α × (1 − u)]. The alternatives are shifted x, or shifted x raised to a fitted power. Fit pooled squared error, evaluating the same AX4 samples between first contact and 30 minutes after last contact. The code excludes targets within 600 s of gaps over 120 s. Earlier gaps can still affect the running state. The sensors have separate daytime scales. The calibrated variant also subtracts each station's local median fifth percentile of AX4 over its four total eclipses, 2 and 3 counts. This uses target-site calibration data.

| Model | Median error in percentage points | Records on which illumination history wins |
| --- | ---: | ---: |
| Fixed shift | 3.785 | 10/10 |
| Shift and power | 1.621 | 9/10 |
| Illumination history | 1.319 | — |

The exception against shift and power is Apollo 14 in April 1977. Without subtracting the dark level, the history model beats the shift in 7/10 and the shift and power model in 10/10. Its median error rises to 3.282. The fitted time constants of 842 and 1,059 seconds describe a predictor. A mechanism and general advantage on unseen deployments remain open.

## Three days before shutdown

Both [September 27, 1977 tests](plan.md) passed. At Apollo 14, AX6 dipped 32.16% and the low readings centered at 08:18:31 UTC, 85 seconds later than the geometric peak. At Apollo 15 the dip was 7.79% and centered at 08:30:04, within one second of prediction. Both had over 99% central coverage. The centers were about 11½ minutes apart, in the predicted order. The close timing at Apollo 15 is a coincidence within the sampling interval. The event is a known eclipse.
