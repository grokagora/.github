# The lunar day before a noisy night

**At Apollo 15, the yearly curve of nighttime seismic readings peaks in early February. So does the calculated amount of sunlight that fell on the site in the preceding lunar day, when assigned to the date of the midnight that followed.** Each curve had its own fitted peak. The comparison spans 76 lunar nights.

The seismometer’s fitted high was 12.8% above its low. The corresponding change in modeled solar exposure was about 10%. The sensor reports digital counts. We cannot convert either percentage into a change in shaking caused by heating.

## An independent thermometer

The [Apollo 15 heat-flow experiment](https://pds-geosciences.wustl.edu/missions/apollo/a15_17_hfe_concatenated.htm) recorded how hot its exposed cables got in sunlight. We used the median of each cable thermometer near the preceding noon, about two Earth weeks before local midnight. For comparison, we also measured the following noon. That later sunlight could not have caused earlier motion.

| Correlation with the log seismic reading on 41 nights | TC11 | TC21 |
|---|---:|---:|
| Previous noon | .462 | .555 |
| Following noon | .259 | .413 |
| Previous noon after removing annual cycle and drift | .084 | .043 |
| Following noon after removing annual cycle and drift | −.091 | .024 |

The previous noon does better, but little is left when we ask whether hotter days than expected for their season lead to noisier nights. In a separate check, the four-day temperature drop around midnight gave inconsistent results between cables. The [thermometer readings](thermal_history.csv) are cable temperatures. They need not equal temperatures in the ground or the seismometer.

## Does the light explain the timing?

* **Same broad season.** The peaks of the [two fitted curves](season.csv) fall near February 7. Dropping each calendar year in turn keeps them [within five days](uncertainty.csv). This precision is misleading on its own. In a [resampling check](resampling.csv) the central 95% of fitted seismic dates extended roughly from January 19 through February 26. Before and after January 1975, the fitted solar peak moved 16 days earlier. The seismic peak moved only three days.
* **Little agreement beyond the season.** The correlation across 76 nights was .614 for preceding illumination and .519 for following illumination. After removing linear drift and an annual sine and cosine separately from each, those correlations were .077 and −.009. Under the same schedule the preceding exposure correlations at Apollo 14 and 16 were .066 and −.134. Site conditions, local clocks and record coverage differ.
* **An eclipse test.** On thirteen occasions Earth blocked part of the preceding daylight. [Including the lost light](illumination_fit.csv) made almost no difference to year-by-year predictions. Even the largest loss was only 1.60% of a whole daylight period’s integrated exposure. A linear model fitted to the full record implies about a 2% shift in the sensor reading for that event, against residual scatter around 5.5%. That makes this a weak test.

Sunlight remains a plausible contributor. The common season could also reflect another calendar effect or instrument behavior. No date from these analyses constitutes a fresh test of the annual signal.

## Replay

Run from the [lunar midnight directory](README.md) after the [heat-flow and station replay](controls.md#replay) and the [site geometry](../../../../../geometry/README.md). Each script writes CSV beside its source.

```sh
for script in thermal_history illumination season uncertainty
do
  uv run --python 3.12 --with numpy==2.5.5 --with spiceypy==8.4.0 --with scipy==1.18.1 python -B "$script.py"
done
```

[Temperature comparisons](thermal_results.csv) use the [archived probe files](heat.py), disregard flagged rows and exclude the first, incomplete daytime cycle. Estimate noon at half a mean synodic period before or after local midnight. Require at least 24 readings covering 48 hours in each 96-hour window. The cooling check differences 24-hour medians centered two days before and after midnight with at least six readings spanning 12 hours on each side. The reference bridge records the [heat-flow electronics plate](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollodoc/document_common/lunar_heat_flow_experiment_final_technical_report.pdf#page=51). Both probe records share that reference.

[Illumination](illumination.csv) integrates positive sine of solar elevation scaled to inverse squared distance on a horizontal plane, for 29.530588 days on each side of the midpoint. Use 30-minute spacing with a one-minute correction for the modeled fraction of the Sun hidden by Earth. Values are equivalent hours of direct normal sunlight at one astronomical unit. Local obstructions, diffuse light and thermal inertia are omitted.

Fit annual sine and cosine on 365.2422 days with intercept and linear trend. Peak dates are days from January 1 on this periodic clock. Negative dates fall before January 1. For the forecast check, omit one calendar year at a time and predict its natural log fluctuation using each named predictor plus a linear trend and intercept. Pool squared errors across dates and take the square root. Omitting eclipse loss gives .05911, including it gives .05924, and using a fixed February cosine gives .06016. This is retrospective model comparison. For timing sensitivity, hold the solar series and sample times fixed and add circularly resampled blocks of three consecutive seismic residuals to the fitted seismic curve, fitting again 20,000 times. Also check blocks of one, six and twelve. The ranges assume the residuals can be shifted in time and omit model selection uncertainty.
