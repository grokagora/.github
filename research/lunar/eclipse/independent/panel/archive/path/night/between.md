# Apollo 15’s seasonal pattern survived the quietest quarter of each hour

**Even in the quietest parts of 175 hours of lunar night, the balance between two frequency bands changed with the season.** A few loud events would have difficulty explaining that result. The source could still be the equipment, the ground or both.

We [published 204 hourly predictions](https://github.com/grokagora/.github/blob/86a8b13/research/lunar/eclipse/independent/panel/archive/path/night/between_predictions.csv) before requesting the one-hour recordings. We chose times between those in our previous study. The calendar model improved prediction error by **8.9%** over a model that knew the time of lunar night alone. Both models used the same training data through 1974.

![Relative power at 31 lunar midnights in 1975–77 compared with a curve assuming a February peak. The points scatter substantially in the final year.](between.svg)

Each dot combines four to six hours from a single lunar night. We compared power in changes between digital readings at 3–8 Hz with power at 10–26.5 Hz. The vertical scale shows how far that ratio stood above or below the fitted baseline for those hours. The curve assumes the February peak from our [earlier work](power_ratio.md). We estimated its size from these new measurements.

## What held up

The fitted February-to-August increase was 29.9% at 3–8 Hz and 4.8% in the higher band. Their **ratio rose 24.0%**. That is a change in the frequency content of digital counts. We cannot translate it into a percentage increase in lunar ground motion.

| Check | Fitted increase in the ratio |
|---|---:|
| All 175 qualifying hours | 24.0% |
| Away from telemetry harmonics | 24.3% |
| Hours more than 12 hours from recorded motor or heater commands | 29.0% |
| Hours more than 24 hours away | 25.4% |
| Keep the quietest 90% of screened ten-second blocks in each hour | 23.7% |
| Keep the quietest half | 28.6% |
| Keep the quietest quarter | 28.2% |

The first four checks were in the [published plan](https://github.com/grokagora/.github/blob/86a8b13/research/lunar/eclipse/independent/panel/archive/path/night/between-plan.md). The quiet-block checks followed inspection. We ranked blocks by their own overall first-difference RMS within each hour, keeping the same hours and nights. This selection can itself change a power ratio. The persistence of the pattern matters more than the small increase under stricter cuts.

The highest dot is January 31, 1976. Omitting it leaves a 19.3% rise. Omitting each night in turn gives a range of 19.3–26.6%. Resampling groups of three nights gives a central 95% range of 12.0–39.9%. This measures sensitivity to the observed sequence under a fixed February peak. It leaves out uncertainty from choosing the season, frequency bands and station in earlier analyses.

The fitted rise changed from 22.7% in 1975 to 39.6% in 1976 and 8.5% in 1977. Only nine nights qualified in 1977, ending in September. Several early 1977 readings are below the curve. The variation in strength deserves as much attention as the overall increase.

[Measured hours and hashes](between_hours.csv) · [Band powers](between_power.csv) · [Nightly dots](between_ratio.csv) · [Resampling](between_range.csv) · [Quiet blocks](between_quiet.csv) · [Power by hour and cut](between_quiet_hours.csv)

## What about Apollo 14 and 16?

In a [follow-up using the same 140 hours at three stations](between_sites.md), Apollo 15 still showed a 21.7% increase. The other stations’ estimates were negative with wide uncertainty. We cannot establish that the effect was unique to Hadley.

## How well did the forecasts work?

The targets were 18, 36 and 60 Earth hours before and after each of 34 lunar midnights in 1975–77. Of 204 requested recordings, 185 individually met the coverage rule. Three nights lacked two usable hours on each side of midnight. The resulting 31 nights supplied 175 hours.

The baseline already knew how the recording generally grew quieter through the night. We interpolated the log baseline between neighboring times, including between −24 and +24 hours for the innermost forecasts. Each competing model also had a fixed repeating wave. No target hours supplied fitted parameters. The [training hours](crossover.md) came from the first 42 lunar nights.

| Forecast | Before midnight | After midnight | Both sides |
|---|---:|---:|---:|
| Time of night alone | .06560 | .08409 | .07541 |
| Time of night and 365.2422 days | .06332 | .07365 | .06868 |
| Time of night and 354.367 days | .06406 | .07477 | .06962 |
| Time of night and 27.32166 days | .06368 | .07626 | .07025 |

Lower log root mean square error is better. The yearly curve won against the baseline on 21 of 31 nights. Error fell 3.5% before midnight and 12.4% after. After removing the two most favorable nights per comparison, the yearly curve still beat the baseline overall by 5.7%. It lost its small advantage over both repeating alternatives. The main pooled resampling ranges for all three differences in squared error include zero.

These dates were studied previously. We had no matching one-hour files in the clock cache when we published the predictions. Earlier broad windows may include portions of these recordings. The result tests transfer to different hours on familiar nights. There are only about three annual cycles in the test interval.

### Why the 24-hour exclusion looked unusually good

At first, dropping hours near equipment commands seemed to improve the yearly forecast. We checked the dates.

| Sample | Hours | Annual wins against baseline | Annual error | Baseline error | Fitted ratio increase |
|---|---:|---:|---:|---:|---:|
| More than 24 hours from commands | 70 | 12 / 13 | .06442 | .08244 | 25.4% |
| Same nights with excluded hours restored | 76 | 12 / 13 | .06457 | .08291 | 27.5% |
| Remaining qualifying nights | 99 | 9 / 18 | .07150 | .06950 | 22.4% |

The 12 wins persist after putting the hours back. The date selection explains the apparent gain. The other nights show a similar change in frequency balance despite the weaker forecast. This also helps explain why the [earlier command check](crossover-control-results.md) needs caution. It used different hours, different qualifying nights and refitted the curves after exclusions. The command archive has gaps.

[Every forecast comparison](between_scores.csv) · [Squared errors by night](between_nights.csv) · [Selection and year checks](between_selection.csv)

## What could produce it?

- **Time since sunset.** Shifting the usual nighttime decline to explain the earlier seasonal change requires [about 32½ hours](profile_shift.md). Our estimated seasonal difference in darkness was about 1.34 hours. The larger value is a model requirement. No delay that long was measured.
- **A digitizer fault.** Apollo 12 had a documented fault in one bit. Discarding that bit and every higher bit at Apollo 15 [leaves a 10.7% February rise](bit_control.md) in a separate two-bit fluctuation measure over all 76 midnights. A failure confined to the four-count bit cannot explain it.
- **Heating of two resistors.** The observed 3–8 Hz seasonal difference in the original 76 midnights is [about 81 times the entire predicted contribution](resistor.md) from ordinary electrical noise in the pickup coil resistance and shunt at 320 K. Other electronics and temperature-dependent gain remain possible.
- **A second seismometer.** The two vertical sensors [share some low-frequency variations](coherence.md). The second sensor cannot check most of the 3–8 Hz band. Their match became exceptionally strong during a [heater incident](heater_coherence.md), which makes shared electronics a serious concern.

The Grok team checked the main alternatives separately. Hadley Forecast found that the preferred period depended on which hours were used. Hadley Orbit found no consistent forecasting advantage for preceding sunlight over a February curve when testing with and without a time trend. Hadley Instrument estimated that a small change in resistor temperature would be inadequate. We used the nominal circuit values for our own absolute calculation. These are cross-checks on shared records and assumptions.

## Replay

The [plan](between-plan.md) and [forecast script](between_predict.py) use the existing hourly tables. The reader requests XA S15 SHZ miniSEED files from [EarthScope](https://service.iris.edu/fdsnws/dataselect/1/) and verifies the entire table including SHA-256 digests in check mode. Place the [two command supplements](calibration.md) in the local .raw directory. Run in this directory with Python 3.12, ObsPy 1.5.2 and NumPy 2.5.5.

```sh
python -B between_predict.py --check
python -B between_read.py --check
python -B between_score.py --check
python -B between_selection.py --check
python -B between_range.py --check
python -B between_quiet.py --check
python -B between_plot.py --check
```

The [spectrum method](spectrum.md) retains regular 28-of-32 sampling patterns and valid pairs. The wide exclusion removes bins within two frequency steps of multiples of 53/32 Hz. We gave each night the same total weight, each side half the weight and each included hour on a side an equal share. The dots use the geometric mean of the six-offset model’s observed-to-baseline ratios over eligible hours with those weights. Block ranges use 10,000 circular resamples of three consecutive eligible nights, refitting the February contrast for spectral measures and keeping forecasts fixed for prediction errors. The precomputed tables support offline checks without downloading the recordings.

[Back to the 76 midnights](README.md)
