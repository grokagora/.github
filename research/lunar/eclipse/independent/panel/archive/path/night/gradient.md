# Did the change in temperature across buried soil layers predict the signal?

**The upper end of a buried thermometer pair cooled relative to the lower end in 531 of 533 comparisons. The size of that change told us almost nothing about the seismometer’s frequency balance.** A second heat-flow probe gave a similar result. The shallowest of these usable sensors was 35 cm underground. The surface layer and individual rocks could behave differently.

## What we measured

The heat-flow experiment was a separate instrument at Apollo 15. We used its paired sensors to measure temperature differences across depths. We subtracted the upper reading from the lower one and divided by their vertical separation. A rise in this signed gradient means the upper sensor became colder relative to the deeper one.

For each seismic hour we compared the gradient six hours earlier with the gradient thirty hours earlier. The target was the natural log of the ratio of 3–8 to 10–26.5 Hz power in successive changes of the seismometer's digital readings. We accounted for time of night, annual sine and cosine, and linear drift. We tested prediction by holding out each year of 1971–74 in turn.

| Sensor pair | Nights | Hours | Adjusted correlation with preceding change | Held-year error reduction | Correlation with following change |
|---|---:|---:|---:|---:|---:|
| Probe 1, 35–84 cm | 42 | 533 | −.035 | −0.02% | +.052 |
| Probe 2, 49–97 cm | 41 | 533 | −.005 | −10.48% | −.013 |
| Probe 1, 91–139 cm | 42 | 554 | +.024 | −45.34% | −.004 |

Negative error reduction means prediction got worse. The two shallower pairs gave correlations of −.046 and +.010 when we examined changes within individual nights. The [forward check](gradient_scores.csv) on 41 hours from three additional nights in 1975 gave error reductions of 0.15% and 0.01%. Those three nights cannot test a full seasonal cycle.

The gradient **level** six hours earlier gave a larger association on probe 1 at 35–84 cm (−.205). The level six hours later did almost as well (−.200). The earlier level gave −.062 within nights, and adding it increased error by 10.7% when we allowed quadratic drift in the baseline. This timing fails to distinguish a delayed effect from two slowly changing readings.

The sensor at 35 cm is also sensitive to heat traveling down the access tube. [A study of the May 1975 eclipse](https://doi.org/10.1029/2018JE005579) showed that direct sunlight affected TG11A. Our nighttime comparisons avoid direct sunlight at the measurement times. The recorded gradients can still differ from the undisturbed soil.

## Why some deep readings changed abruptly

Two unusually large departures at 91–139 cm coincided with deliberate heating. The [August 1971 operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=203) also records switching a central station heater to support the experiment. A [February 1972 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1972.pdf#page=34) identifies a 36-hour heater test at probe 1. Removing those two nights reduced the deep pair's 45% prediction penalty to a 1.1% improvement. The adjusted correlation then pointed in the opposite direction from the planned prediction (−.222).

A [third heater test](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1972.pdf#page=54) ran for 48 hours in March 1972. All three nights were among six with unusually frequent readings. In an exploratory check we dropped all six. This [screen](gradient_cadence.csv) catches possible changes in operations. An altered sampling rate by itself does not establish heater use. The 35–84 cm and 49–97 cm correlations were then −.012 and −.108, respectively.

Across **452 hours on 36 nights** shared by all three thermometer pairs after that cut, the fitted February-to-August rise in the seismic ratio was **33.3%**. The estimated February minus August gradient levels six hours before the recordings differed in sign across probes (−0.378 K/m at 35–84 cm and +0.242 K/m at 49–97 cm). Allowing quadratic drift preserved those signs. The probes sampled different depths and boreholes. We cannot infer a common annual change in mechanical stress from them.

## Method and replay

[Local plan](gradient-plan.md) · [Matched hours](gradient_hours.csv) · [All comparisons](gradient_scores.csv) · [Common-hour seasonal estimates](gradient_annual.csv) · [Single thermometer comparison](thermal_band.md)

We used the [PDS instrument geometry and flags](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/document/bundle_documentation.md). The frequently saturated upper bridge of the second probe was excluded. For TG11, TG22 and TG12 take the median simultaneous temperature difference within three hours of each target. Require three unflagged observations spanning at least three hours. Keep sets with estimates at −30, −6, +6 and +30 Earth hours. The following change uses +30 minus +6 hours. These windows are separated from the seismic hour.

Use [the existing 14 signed offsets](crossover.md), regular ten-second blocks and the eight-count jump screen. Require 180 usable blocks per seismic hour and three matched hours on each side per night. Each night and each side of midnight carry equal weight. The error measure is the weighted root mean square of held-out log ratio errors. Correlations use residuals fitted on 1971–74. Within-night checks subtract each night's weighted mean from all inputs and outputs first. In the 1975 check the model used all earlier years. The heating exclusions and common-hour seasonal fits followed inspection. To screen cadence, count successive intervals at most ten minutes long in the TG12 table within 6.375 days of each midnight through 1974. Drop nights with at least 100 such intervals. The annual contrasts use twice the coefficient of a cosine peaking February 1, 1972 with period 365.2422 days. For the ratio exponentiate that difference and convert to percent.

Cache the [hourly recordings](dial.md) including ±4-day recordings through June 1975 and the [three split tables](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/) under `.raw/` with filenames `a15p1f1_split.tab`, `a15p2f2_split.tab` and `a15p1f2_split.tab`. The reader verifies their digests and seismic hashes. The score script uses the published hours and cadence tables without raw downloads. Use Python 3.12 with NumPy 2.5.5 and ObsPy 1.5.2.

```sh
python -B gradient_read.py --check
python -B gradient_score.py --check
```
