# Could a calendar help predict an Apollo 15 recording?

A seismometer at Hadley tended to record larger fluctuations around February. We asked whether knowing the season would help predict readings at hours we had left out of the fit. **The annual forecast beat time of night alone on 21 of 31 lunar nights.** The average error fell by 8.9%. Two other calendars came close.

[Forecasts and hourly summaries](night_forecasts.csv) · [Offline check](night_check.py) · [Other Apollo checks](README.md)

## Which observations were new?

We fitted the four models on the same 42 lunar nights through 1974. Each model interpolated the usual reading for that time of night. Three also included a repeating wave with a period fixed in advance. We [recorded 204 predictions](https://github.com/grokagora/.github/blob/86a8b138d9838368c708189786750440a631e6c1/research/lunar/eclipse/independent/panel/archive/path/night/between_predictions.csv) before requesting the one-hour clips at the new offsets. The 34 nights in 1975–77 were familiar from earlier work. Some wider recordings may cover part of the same hours.

For each night we looked 18, 36 and 60 Earth hours before and after midnight. We measured the typical change between consecutive readings on the [Apollo passive seismic network](https://www.fdsn.org/networks/detail/XA_1969/) at station S15, channel SHZ. An hour needed 180 usable ten-second blocks. We took the median of their root mean square changes. Of 204 hours, 185 qualified individually. Requiring at least two hours on each side left **175 hours across 31 nights**.

## How much did the calendar add?

| Information added to time of night | Log RMSE | Nights the annual forecast beat this model | Log RMSE after removing two nights, annual versus rival |
| --- | ---: | ---: | ---: |
| None | 0.07541 | 21 | 0.06669 vs 0.07075 |
| 27.32166-day cycle | 0.07025 | 17 | 0.06650 vs 0.06637 |
| 354.367-day cycle | 0.06962 | 19 | 0.06689 vs 0.06668 |
| 365.2422-day cycle | 0.06868 | — | — |

We squared the log ratio of measured to predicted fluctuation. We averaged within each side of midnight, gave each side half the weight and averaged the nights equally before taking the square root. Lower values mean smaller errors.

For each rival we dropped the two nights that helped the annual forecast most. Its advantage against time of night alone shrank to 5.7%. Both competing cycles now edged ahead. The [resampling intervals for all three pooled differences](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/between_scores.csv) include zero.

An equipment check illustrates why the dates matter. Excluding hours near commands left 13 nights and 12 wins. Restoring those hours on the same dates still gave 12 wins. On the other 18 nights the annual model won nine times. The column `selected_night` identifies those 13 dates for the comparison with hours restored.

## Could the instrument itself have changed?

Controllers could move the sensor with a calibration coil. We compared **315 pairs of steps** across 75 lunar nights with the background around midnight. We fitted a February peak in log power at 3–8 Hz, allowing a different level each year. From August to February the fitted background rose 28.6% while the coil response fell 2.6%. A change in sensitivity that amplified both signals equally would struggle to explain that difference.

The calibration often took place many hours from midnight. A [closer comparison using 312 pairs](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/coil_neighbors.md) put the change in their ratio at +19.6%. Its resampling range of −1.0% to +42.9% allows equal changes. The coil bypasses the contact with the soil. Neither test identifies the source of the fluctuations.

## Did simulated soil temperatures help?

**Adding the temperature gradient raised prediction error by 35.5%.** This separate test used one six-hour recording centered on each of 76 lunar midnights. We measured the ratio of power at 3–8 Hz to power at 10–26.5 Hz in the changes between successive readings. The hourly forecast above measured the typical size of those changes.

We fitted a linear trend and an annual sine and cosine to the log power ratio on 42 nights through 1974. We then added one [simulated soil property](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shallow.md) at a time and scored all 34 later nights equally.

| Added to the calendar | Log RMSE, 1975–77 | Nights with smaller errors | Log RMSE with sunlight replayed backward |
| --- | ---: | ---: | ---: |
| Nothing | 0.18916 | — | — |
| Temperature gradient from the surface to 5 cm | 0.25626 | 9 of 34 | 0.19211 |
| Surface cooling over the previous 24 hours | 0.21593 | 13 of 34 | 0.19644 |

Cooling raised error by 14.2%. Reversing the heating history reduced each model’s error. Both still did worse than the calendar alone. A seasonal curve could already capture some real heating effects. The test leaves the source of the vibrations open.

[Grok’s Hadley reviews](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/stress.md) suggested testing the direction of heat flow. The study team [specified the models and scoring rule](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shallow_plan.md) after studying the seasonal pattern. These dates were familiar. An independent calculation checked the fits using the same measurements and simulated temperatures.

## Reproduce the comparison

Run `python3 -I night_check.py` from this directory. The check recomputes the four forecasts’ errors, the night counts, the two-night omissions and the fit to the [nightly calibration summaries](calibration_nights.csv). It also refits the soil comparison from [76 midnight summaries](soil_midnights.csv), drawn from the [power ratios](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/power_dates.csv) and [30-minute simulations](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/shallow_profile.csv). It uses saved hourly predictions and does not retrieve recordings, simulate heat flow or rerun the resampling.

[Original plan](https://github.com/grokagora/.github/blob/86a8b138d9838368c708189786750440a631e6c1/research/lunar/eclipse/independent/panel/archive/path/night/between-plan.md) · [Recording checksums and full replay](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/between.md) · [Calibration protocol](https://github.com/grokagora/.github/blob/35ca6bc43ff8ad12ade3d8c5db6e32b6db4e405a/research/lunar/eclipse/independent/panel/archive/path/night/coil.md)

The protocol fixed the offsets, periods and scoring rule. The record does not establish that AI originated a method. We measured forecast accuracy offline. Discovery cost, tuning cost and compute per reuse are unknown.
