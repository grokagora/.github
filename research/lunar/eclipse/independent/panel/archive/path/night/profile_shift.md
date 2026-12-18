# How far would the nightly decline have to move?

**About 32½ Earth hours between February and August.** That is how far we had to shift the fitted decline at Apollo 15 to reproduce the seasonal rise by timing alone. The [estimated change in time since sunset](twilight.md) was 1.34 hours. The larger value describes what a model requires. We have no measurement of a delay that long.

We used 1,020 previously studied hours on 76 lunar nights. At each of 14 times from five Earth days before local midnight to five days after, the score measures how much adjacent digital readings usually differ. We estimated the usual decline and seasonal effects from 573 hours on 42 nights through 1974. We checked predictions on the other 447 hours from 34 nights in 1975–77.

| What changes with the season? | February rise | Overall error | Nightly mean error | Within-night shape error |
|---|---:|---:|---:|---:|
| Nothing | 0% | .08371 | .05164 | .06589 |
| Timing, with a fixed 1.34 h contrast | 0.31% | .08336 | .05108 | .06588 |
| Timing, with a fitted 32.49 h contrast | 7.88% | .07938 | .04455 | .06570 |
| Same percentage at every hour | 8.24% | .07953 | .04457 | .06587 |
| Same addition in digital counts at every hour | 8.58% | .08018 | .04464 | .06661 |

The rise compares February 1 with half a year later using the geometric mean across all 14 offsets. The 1.34-hour contrast is an illustration based on a previous 42-night estimate. It does not use a sunset calculation for each night. Errors are root mean squares in natural logs of the recorded score. Each night and each side of midnight carry equal weight. For the shape error, subtract the mean prediction error of each night before scoring.

## Why these explanations are hard to separate

If the reading falls by the same percentage every day, moving the curve by a few hours is mathematically identical to multiplying all the readings by one factor. Only a change in the rate of decline helps separate them. We let a cubic curve describe the average log decline, kept a separate baseline for each offset in every model, and gave the timing and percentage models the same two adjustable seasonal coefficients.

The free shift improved shape error by just 0.27% compared with percentage scaling. It won on 20 of 34 nights. The difference in mean squared shape error was −0.000023. The central 95% of three-night block resamples ranged from −0.000072 to +0.000028, with the original fits held fixed. Leaving 1976 out reversed the small advantage. A straight decline in log score tied exactly, as expected.

The fitted timing contrast was 25 to 40 hours when omitting one training year at a time, 33 hours with a quadratic curve and 32.5 hours on nights with complete coverage. Shifting the outermost hours requires extending the fitted curve beyond the observations. Scoring only the 317 later hours within four days of midnight gave similar results, with shape errors of .06337 for timing and .06349 for percentage scaling.

The seasonal change in elapsed darkness looks much too small on this model. A temperature-dependent response in the soil or equipment could behave differently. These data do not establish which process caused the seasonal rise.

[Analysis plan](shift-plan.md) · [All forecasts](profile_shift.csv) · [Fitted profile](profile_levels.csv) · [Errors by night](profile_nights.csv) · [Resampling](profile_comparison.csv)

## Replay

From the same directory as [crossover.py](crossover.py), [dial.csv](dial.csv) and [minute.csv](minute.csv), run the check with NumPy 2.5.5 and SciPy 1.18.1.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 python -B profile_shift.py --check
```
