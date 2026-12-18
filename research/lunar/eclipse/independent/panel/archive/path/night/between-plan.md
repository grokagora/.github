# Predict the hours between earlier measurements

The February effect comes from a set of 76 Apollo 15 nights that we have studied repeatedly. The earlier forecasts used per-offset training means. Here we will predict the absolute readings at six other times without estimating any means from those offsets. The 34 nights in 1975–77 are familiar. Some broader analyses may include parts of the target hours. These exact one-hour files are absent from our clock cache. We will publish all predictions before requesting the files.

## What to predict

Use the original 14 signed offsets from [the crossover test](crossover.md), only through 1974. Regress the log of the screened one-hour score on one intercept per offset plus shared sine and cosine at the true hour center. Give each night equal weight, half per side, then equal weight per usable hour there. Fit the fixed periods 365.2422, 354.367 and 27.32166 Earth days and a baseline with just the intercepts.

For every 1975–77 night predict at 18, 36 and 60 hours either side of local midnight. Linearly interpolate the intercept in log space between the two neighboring signed offsets. Keep the seasonal coefficients unchanged. No target data enter any prediction.

## How to judge it

Take the median of ten-second first-difference RMS scores with at least 390 valid pairs, a nonzero change and no step greater than eight counts. Require 180 such blocks. Include nights with at least two of three eligible hours per side. Compare log root mean square error with the same weighting as training. We expect the annual forecast to beat the baseline overall and on each side. Report both other periods regardless of outcome, the number of nights won, and sensitivity to dropping the two most favorable nights per comparison. Repeat on complete nights and after excluding centers within 12 and 24 hours of an accepted motor or heater receipt. The command archive has gaps.

As a secondary check, use the [midnight spectrum method](spectrum.md) on each hour with at least 180 regular screened blocks. Fit a cosine peaking February 1 and one intercept for each signed offset. Use the same weights and eligibility rule. We expect the ratio of 3–8 to 10–26.5 Hz power to rise toward February. Repeat away from telemetry harmonics and after the command exclusions. Report the individual bands. These are digital readings and cannot identify the physical cause.
