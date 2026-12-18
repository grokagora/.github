# Did the top five centimeters of soil predict the seasonal rise?

**A model of the Moon’s surface cooling did worse than the calendar.** We calculated how warm the ground at Hadley could have been at the surface and five centimeters below it. A large temperature difference could contribute to thermal stress. Adding that difference to the prediction raised the error on 34 later lunar nights by 35%. Adding the amount the surface cooled in one Earth day raised the error by 14%.

These are simulated temperatures. The [actual buried thermometers](thermal_band.md) were deeper. Neither test measures the stress in a particular rock or the movement of the soil next to the instrument.

## What happened on later nights?

We [set the test](shallow_plan.md) before computing the temperature profile. We knew the seasonal pattern and had studied [total sunlight](illumination.md) on these dates. Fit the log ratio of [3–8 to 10–26.5 Hz power](power_ratio.md) on 42 lunar midnights through 1974. Score the predictions on 34 midnights in 1975–77. The calendar model contains a linear trend, an intercept and an annual sine and cosine.

| Added to the calendar | Later root mean squared error | Nights with less error than calendar alone | Error when forcing runs backward |
|---|---:|---:|---:|
| Nothing | .1892 | — | — |
| Temperature gradient from surface to 5 cm | .2563 | 9 of 34 | .1921 |
| Surface cooling over one Earth day | .2159 | 13 of 34 | .1964 |
| Both | .2563 | 9 of 34 | .1914 |

Running the heating history backward lets **later** sunlight stand in for previous sunlight. This impossible causal direction performed better than the physical direction for every addition. Neither improved on the calendar. Replacing the annual sine and cosine with the two thermal terms while retaining the trend gave .1935.

### Why timing alone can mislead

At the sampled midnights the model predicted surface temperatures from 99.8 to 100.8 K and temperatures at 5 cm from 225.8 to 229.8 K. The calendar and trend already explained 95.6% of the modeled gradient variation and 92.0% of the cooling variation in the first 42 nights. Small differences from those curves had little relationship to the seismic ratio later. After fitting calendar and trend separately in the later period, the residual correlations were +.018 for gradient and +.073 for cooling. The error increases measure how poorly the fitted coefficients carried forward. They do not measure the strength of a physical effect.

At double the depth and time resolution the error increases were 35.4% and 14.0%. A follow-up starting 1,500 days earlier and varying the starting temperature from 230 to 270 K gave increases from 18.8% to 42.2% and from 11.5% to 22.5%. The magnitude depends on initialization. The conclusion about prediction held across these checks.

## How we simulated the soil

[The model](shallow_read.py) applies one-dimensional heat conduction through 1.05 m of soil. It uses [Hayne et al. 2017, Appendix A and Table A1](https://doi.org/10.1002/2017JE005387) for the temperature-dependent heat capacity and conductivity, density profile with 6 cm scale height, internal heat flow of 0.018 W/m², solar constant of 1,361 W/m² and infrared emissivity of 0.95. We simplified the albedo to a constant 0.12. We used the [site geometry](illumination.py) at hourly intervals, interpolated sunlight to each step midpoint and reduced it by the mean occulted fraction in the archived one-minute eclipse curves. Outside that eclipse record the model uses open sky.

Each step uses heat capacities at the previous temperatures, implicit conduction and linearized outgoing thermal radiation. Start at 250 K everywhere at day −1,000 relative to January 1, 1972. Reverse the forcing from day +3,000 for the control. This gives more than two Earth years for the column to adjust before the first sampled midnight in each direction. Use 30-minute steps and 25 depth nodes. For the resolution check halve each time step and depth interval. The gradient is the temperature at 5 cm minus the surface temperature divided by 0.05 m. Positive drop means the surface cooled since the same time one Earth day earlier in the simulation.

The model assumes uniform horizontal soil and omits local shadows, rocks, hardware and lateral heat flow. Differences between a specific outcrop and the modeled soil could matter. A relationship that depends on a threshold, accumulated damage or a different depth can escape this comparison.

## Replay

[Temperature profiles](shallow_profile.csv) · [Initialization checks](shallow_spin.csv) · [Fits for both bands and the ratio](shallow_fits.csv) · [Scoring script](shallow_fit.py)

Run in this directory. The first command uses the same SPICE kernels as the [illumination calculation](illumination.md#replay). In the fits table, positive gain means lower prediction error.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with spiceypy==8.4.0 --with scipy==1.18.1 python -B shallow_read.py --check
uv run --python 3.12 --with numpy==2.5.5 --with spiceypy==8.4.0 --with scipy==1.18.1 python -B shallow_fit.py --check
```
