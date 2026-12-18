# Did the slow horizontal readings follow the seasonal signal?

**The two horizontal channels gave little evidence for a common seasonal tilt.** In 52 lunar nights the fitted February excess in the short-period power ratio was 32.65%. Including the X reading changed it to 32.74%. Including Y instead gave 32.52%.

The [instrument manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=103) describes the long-period tidal outputs as sensitive to local tilt. The horizontal channels share the station, electronics and thermal environment with the seismic record. Leveling can change their offsets. This is a check on the instrument, and cannot independently establish whether the ground moved.

## What changed during the night?

| Horizontal measure | Nights | Correlation with temperature code | Correlation with February curve | Correlation with log power ratio |
| --- | ---: | ---: | ---: | ---: |
| X median | 52 | −.006 | +.044 | −.033 |
| Y median | 52 | +.172 | −.063 | −.045 |
| X change | 37 | +.457 | +.236 | +.091 |
| Y change | 37 | −.138 | −.190 | −.301 |

The largest apparent links relied heavily on four early nights. Starting in 1972, the correlation between X change and the temperature code fell to +.130, while the link between Y change and the log power ratio weakened to −.101. Changes in X switched sign against the ratio, from +.091 to −.204. These are exploratory comparisons on a subset of the record.

## Data and controls

The [word map](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=122) places tidal X and Y in words 35 and 37 of even frames and the instrument temperature code in word 37 of odd frames. Use raw counts throughout. Extract the 57 nights covered by the normal-format Apollo 15 tapes from August 1971 through February 1976. The other 19 nights require a different tape format and are outside this comparison.

Use the same [receiver and scan filters](receivers.md#methods-and-replay) as the tracking check. Take the median of 45 readings per channel per complete 90-frame scan, then the median across scans within each six-hour window. The scan counts and temperature medians match [the heater record](heater.md) on every night. Define changes as the final hour's median minus the first hour's median, assigning scans by their start time and requiring ten or more in each hour.

Require automatic heating enabled in every retained scan, median temperature code 500–560, both tidal medians inside the converter limits and no recorded heater or leveling motor command within 12 hours of the center. [All scores](tilt_scores.csv) also report exclusions of 24 and 48 hours and the 12-hour screen from 1972 onward. The screen cannot eliminate earlier leveling changes or [shared converter effects](mux.md).

All correlations remove a linear time trend. For changes, also control for the within-night temperature change when it varies. The February correlation additionally controls for the median temperature code. The log ratio correlation also removes annual sine and cosine terms, with period 365.2422 days starting February 1, 1972. The outcome is the log 3–8 to 10–26.5 Hz power ratio in successive changes of the short-period readings, using the full series in [power_dates.csv](power_dates.csv). The February contrast compares fitted opposite phases with other predictors held fixed. The tidal contrast is in counts and the ratio contrast is a percent.

## Replay

Use the [normal-format tapes](gain.md#reproduction) and [command files](calibration.md#replay) in their existing cache locations. Run both scripts from this directory. The second can run from [the decoded table](tilt.csv) alone.

```sh
python -B tilt.py --check
python -B tilt_score.py --check
```
