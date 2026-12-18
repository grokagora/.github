# Can the early part of the lunar night predict the late part?

**At Apollo 15 a yearly curve predicted across midnight more accurately than a fixed 27.32-day cycle on 26 of 34 later nights.** We learned the curve from hours before midnight and tested it after midnight. We also reversed the direction. Neither prediction used the midnight recordings that first drew our attention to February.

Each lunar night had up to seven early and seven late hours. Their centers were one, two, three, three and a half, four, four and a half and five Earth days from local midnight. We estimated the seasonal change on one side through 1974. On the other side we used only its average levels through 1974 to set the baseline. We tested on 447 hours from 34 lunar nights in 1975–77. We gave each night the same weight.

| Forecast | Predict early from late | Predict late from early | Both directions |
|---|---:|---:|---:|
| Average by offset | .08251 | .08490 | .08371 |
| Year, 365.2422 days | .07668 | .08298 | .07989 |
| Twelve lunar months, 354.367 days | .07625 | .08524 | .08087 |
| Sidereal month, 27.32166 days | .09319 | .08798 | .09062 |
| Reverse monthly alias, 32.13 days | .08370 | .08359 | .08365 |

These are root mean square errors in natural logs of the recorded fluctuation score. Lower is better. The yearly curve reduced pooled error by 11.8% against the sidereal month and 4.6% against the average. Both comparisons held in both directions when we omitted any one calendar year. Twelve lunar months did slightly better when predicting the early side. We cannot resolve that period from a calendar year here.

The difference in squared error between the sidereal month and year stayed positive across the central 95% of draws when we resampled later nights in blocks of three. The corresponding ranges for the other three comparisons crossed zero. These ranges measure sensitivity to the later sequence with the models held fixed. They leave out uncertainty in the training data.

## Why the timing matters

The same point in a fixed monthly wave can seem to follow a yearly rhythm if we sample it once each lunar night. Measurements several days apart within each night can distinguish the predictions. In a follow-up we fitted a single 27.32-day wave to the observed schedule and examined its apparent yearly peaks. On the late side the peak would fall about 82 days earlier in the calendar than on the early side. The recorded peaks moved about 25 days later, with a resampling range from 15 days earlier to 72 days later. We cannot establish a shift in the recorded peak itself.

These same dates and hours were previously studied. The [comparison plan](crossover-plan.md) preceded this fit. The [phase check](phase-note.md) followed the first results. We tested specific repeating waves with fixed amplitude. The measurements alone cannot tell us whether the fluctuations come from the ground, the station or the instrument.

[Scores and omitted years](crossover.csv) · [Errors per night](crossover_nights.csv) · [Resampling](crossover_comparison.csv) · [Fitted peaks](crossover_phase.csv) · [Apparent peak shifts](crossover_shift.csv)

Run the following from the directory containing [dial.csv](dial.csv) and [minute.csv](minute.csv).

```sh
python -B crossover.py --check
python -B crossover_shift.py --check
```

## How much depends on a few nights?

The Grok bot Hadley Forecast flagged two dates in a separate analysis. We repeated the challenge using the [nightly errors](crossover_nights.csv) and our own weighting. For each comparison we removed the two nights giving the yearly curve its largest advantage in mean squared error, without refitting. This deliberately stresses the forecast. All 34 nights belong in the main result.

| Target | Dates removed against the average | Year | Average |
|---|---|---:|---:|
| Early | July 15, 1977 and July 26, 1976 | .07377 | .07671 |
| Late | July 15 and August 14, 1977 | .07837 | .07790 |
| Both | July 15, 1977 and July 26, 1976 | .07678 | .07820 |

Those two summer nights are enough to reverse the late-side result. The early prediction and pooled score still favor the year. With the same rule applied separately to each rival, the pooled year still beat the 27.32-day model (.07494 vs .08362) and lost its narrow advantage over 354 days (.07784 vs .07748). The yearly fit captured something the simple monthly wave missed. The exact period and physical cause remain open.

The [equipment check](crossover-control-results.md) also weakens the case for a reliable yearly forecast. It beat the average with a 12-hour exclusion around motor and heater commands and lost with a 24-hour exclusion, which retained only ten test nights.

[All removals and errors](crossover_influence.csv) · [Replay](crossover_influence.py) with `python -B crossover_influence.py --check` · [Return to the 76 midnights](README.md)
