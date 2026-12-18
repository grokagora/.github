# Apollo 15’s clock tracked a thermometer

**The time between telemetry frames closely followed the temperature reading inside Apollo 15’s digital processor. Allowing for that timing drift and which processor was running leaves a fitted February increase of 9.8% in short-period fluctuation, down from 10.3%.**

![Timing residuals against the processor thermometer and the seismometer in 76 lunar nights](clock.svg)

The station had two [digital processors that supplied timing to the experiments](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=100). The [seismic archive paper](https://iopscience.iop.org/article/10.3847/PSJ/ac87af) already described temperature-sensitive sampling. We tested whether this clock also tracked the yearly pattern in seismic counts during the dark interior of the lunar night.

## Take out the calendar

Across [76 midnights](clock_rate.csv), remove an intercept, processor identity, linear drift and an annual sine and cosine from each variable. The remaining variation in frame interval has a correlation of **−.970** with internal thermometer code AT-30 and **+.028** with log short-period fluctuation. The corresponding seismic correlations are +.170 through 1974 and −.100 later. Fitting the processors separately gives +.142 for X and −.370 for Y. A weak pooled result can hide differences.

A second comparison uses changes from one lunar midnight to the next where the same processor was in use on both dates. Across 72 such pairs, the correlations are −.932 for the thermometer and −.016 for fluctuation. [Correlations](clock_residual.csv) · [Adjusted contrasts](clock_adjust.csv) · [Plotted values](clock_points.csv)

## Test on later dates

Fit through 1974 and keep the coefficients fixed on the next 34 nights. Entries are [root mean square errors](clock_holdout.csv) in each instrument’s digital counts. For the seismometer use the [original archive measurement](forecast.md).

| Inputs | Processor thermometer | Seismometer |
| --- | ---: | ---: |
| Earlier mean | 4.61 | .0413 |
| Processor identity | 3.92 | .0467 |
| Processor and frame interval | 1.03 | .0613 |
| Annual curve | 5.03 | .0311 |
| Annual curve plus processor and interval | 1.12 | .0382 |

The frame interval comes from the same night, so this tests reconstruction. Only one of the first 42 nights used Y. Restricting to X alone, interval reduced thermometer error from 2.84 to 0.78 on the 16 later X nights and increased seismic error from .0328 to .0398.

## A switch on the Moon

On [July 28, 1976](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1976.pdf#page=273), operators briefly tried the other processor while investigating transmitter readings. Tracking ID 08 recorded both changes.

| Processor | Complete scans | Interval deviation, parts per million | Median fluctuation |
| --- | ---: | ---: | ---: |
| Y before | 34 | −22.6 | .477 |
| X during | 6 | +13.6 | .462 |
| Y after | 34 | −21.9 | .493 |

This shows that a processor change can shift the measured interval rapidly. Six scans are too few to establish the seismic effect. The report also flags a one-count low reading on X. A one-count difference in the thermometer need not mean actual cooling. We checked [December 8](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=307) and [18, 1971](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=317) and [October 19, 1976](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1976.pdf#page=384) too. Fluctuation changes depend on [window length](clock_switch.csv).

We cannot separate aging from operating history. After fitting an annual wave and linear AT-30 dependence, the [time slope](clock_age.csv) for Y changes from +.20 to +4.50 parts per million per year when we omit its lone 1971 reading. The station clock constrains one source of drift. Changes inside the seismometer remain possible.

## Replay

Take the [filtered scans](receivers.md#methods-and-replay) and [word 33](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=102) frames 25, 46 and 47 for processor indicator AB-6, base thermometer AT-29 and internal thermometer AT-30. Split the two AB-6 clusters near 0 and 128 at 64. Use nightly medians.

Subtract frame index times 32/53 seconds from each of the 90 reception times and take the median to estimate each scan start. For pairs from one receiver, round elapsed time to the nearest whole number of nominal scans. Keep separations of 10–40 scans, about 9–36 minutes, and deviations below 150 parts per million in magnitude. Take the median fractional difference from nominal. A positive value means longer spacing. This includes propagation effects, Earth rotation and possible timestamp errors. Overlapping pairs share data.

Repeat with 2–6 scans for sensitivity and the four [additional tapes](clock_tapes.csv). For switches, keep the same receiver for up to 15, 30 or 60 minutes from the last old or first new AB-6 reading. The table uses 30 minutes. Use the existing receiver cache and optionally `--event-cache DIR` for switch tapes.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B clock_rate.py --check
python3.12 -B clock_plot.py --check
```
