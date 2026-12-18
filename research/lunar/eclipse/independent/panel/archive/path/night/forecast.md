# Could we predict the next 34 lunar nights?

**A yearly curve fitted to the first 42 lunar midnights at Apollo 15 reduced prediction error by 25% on the next 34 compared with using the earlier average.** The curve peaks around February 6. The test measures variation in the seismometer’s digital readings. We still cannot say whether the ground itself moved more.

The point of the check was to keep the curve fixed, including its height and the date of its peak. We already knew the broad annual pattern in these data. This is a retrospective test, and the later readings helped motivate the question.

## What else worked?

We repeated the Hadley Forecast Grok bot’s calculation from [76 midnight readings](midnights.csv). Fit an intercept, sine and cosine on the first 42 readings, from August 1971 through 1974. Use the UTC timestamp of each observation. Keep all coefficients unchanged from January 1975 through September 1977. For the main comparison use the original fluctuation statistic in digital counts, with no adjustment for the average level of the later years.

| Predictor | Root mean square error | Mean absolute error |
|---|---:|---:|
| Average through 1974 | .04132 | .03152 |
| Last available reading, updated each night | .04903 | .03581 |
| Linear trend | .05598 | .04445 |
| 346.62 days | .03825 | .02773 |
| 12 lunar months, 354.367 days | .03346 | **.02380** |
| 365.2422 days | **.03112** | .02386 |
| Yearly cycle plus linear trend | .04629 | .03656 |

The annual curve has lower root mean square error than the earlier average in all three later years. It is closer on 21 of the 34 individual nights. **The 12-lunar-month curve is a serious alternative.** The annual curve beats it on exactly half the dates and loses narrowly on mean absolute error. The record is too short to pin down an exact period.

[All models](forecast.csv) · [Every forecast](forecast_nights.csv) · [Earlier analysis with year averages removed](README.md#the-search-that-led-here)

## Could a monthly oscillation look annual?

Sampling about once every 29.53 days hides much of a cycle that lasts [27.32 days](https://eclipse.gsfc.nasa.gov/SEhelp/moonorbit.html). At each observation the faster cycle is just a little further along. It can take about a year for that slippage to add up to a full cycle. A slightly slower cycle can do the same in reverse.

We compared fixed cycles of 365.2422, 27.32166 and 32.12822 days. Fitting each to earlier midnights gives almost identical errors on the later midnights. The monthly models predict much larger changes over the four Earth days spanning a lunar midnight.

| Model | Error at midnight, 33 later dates | Error in four-day change, 30 pairs | Error in two-day change, 32 pairs |
|---|---:|---:|---:|
| No variation after centering | .05754 | **.02833** | .05061 |
| Annual | .04483 | .02906 | .05090 |
| 27.32 days | .04512 | .04941 | .05705 |
| 32.13 days | **.04456** | .03598 | **.04983** |

For the four-day test, the 27.32-day model makes errors 74% larger than the flat comparison. Neither monthly alternative does well there. The two-day test is less clear. The annual model itself gives no improvement over a flat prediction of the short-term changes. This weighs against a fixed 27.32-day oscillation as the whole explanation. Other causes remain possible.

The second table uses natural logs of the [screened median](quiet.md) to compare proportional changes. It excludes ten-second blocks with a jump over eight digital counts and requires 1,080 surviving blocks. Fit only at the 42 earlier midnights. Take the later value minus the earlier one in each pair. Subtract the average difference separately from observations and predictions before taking the root mean square error. That removes the usual change in level with local time. At midnight center the series the same way. These are comparisons of shapes.

[Comparison design](alias-test.md) · [All three percentiles](alias.csv) · [One day either side](flanks.csv) · [Two days either side](quiet.csv)

## What could account for it?

* **Heating.** Hadley Orbit raised the question of what predicts changes beyond the annual wave. [Modeled sunlight over the preceding lunar day](illumination.md) peaks in the same season. Once we remove annual timing and drift, the correlation drops from .614 to .077. Independent thermometers give a similar result.
* **Electronic gain.** Hadley Instrument proposed comparing relative changes across frequency bands. We [recalculated spectra from all 76 recordings](power_ratio.md). The seasonal increase is stronger from 3 to 8 Hz than above 10 Hz. A fixed source of electronic noise could complicate this comparison.
* **Digitization.** [Matching on the instrument’s resting level](offset_pairs.md) reduces the increase. All eight closely matched night pairs still show larger fluctuations on the February side.

These are checks on the same station. The bots contributed tests. Replaying a calculation on the same data cannot supply a second observation of the phenomenon.

## Replay

Run the [sampling study](sampling.md) to cache the six-hour recordings, then run the [forecast code](forecast.py) from this directory. The one-day check uses the archive hashes in [sampling.csv](sampling.csv).

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B forecast.py --check
```
