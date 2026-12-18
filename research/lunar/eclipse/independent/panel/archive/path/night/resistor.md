# Could warming the Apollo 15 pickup coil explain February?

**The observed February increase was about 81 times the entire electrical noise contribution predicted for two resistors at 320 K.** The calculation covers direct Johnson noise from the pickup coil resistance and its damping resistor. Other noise inside the instrument remains possible. The result cannot establish ground motion.

| Lunar midnights | Fitted February minus August | Model total at 320 K | Observed difference / model total |
|---|---:|---:|---:|
| 42 through 1974 | 0.08530 | 0.000827 | 103 |
| 34 from 1975 | 0.04565 | 0.000827 | 55 |
| All 76 | 0.06684 | 0.000827 | 81 |

Power is in squared digital counts of changes between adjacent readings, summed from 3 Hz to just below 8 Hz. The comparison deliberately allows the entire contribution at 320 K. At fixed resistance and gain, even a **20 K** increase would add only 0.0000517 squared counts. The [Apollo 15 handbook, Table 6-X](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=106) gives the instrument thermometer a 107–143 °F span, equivalent to 20 K. Neither the assumed temperature nor the full span is a measurement of the two components.

## What went into the model

The [flight manual, Fig. 2-46 and pp. 2-93–94](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=117) places the preamplifier at the sensor and subsequent electronics in the central station. We use [Nunn et al. 2020, equations 2, 4 and 16–18](https://link.springer.com/article/10.1007/s11214-020-00709-3) for the nominal short-period response, assuming [zero commanded attenuation](gain.md).

* Hold the magnet still. Treat the 1,800 Ω coil and 2,680 Ω shunt as ideal resistors in parallel at a common temperature, feeding a high-impedance input. Their equivalent resistance is 1,076.79 Ω. The [Johnson noise formula, equation 1](https://nvlpubs.nist.gov/nistpubs/jres/122/jres.122.046.pdf#page=2) gives one-sided voltage power per Hz of 4 k T R. The parallel equivalent already accounts for voltage division.
* Multiply power by (23,700 × 204.8)² for nominal amplification and digital counts per volt. The result before filtering is 0.00044831 counts²/Hz at 320 K. For angular frequency w in radians per second the power response is w²/(w² + 0.31416²) divided by [1 + (w/57.1199)⁸]².
* At 53 samples per second, fold both signs of the first two spectral replicas into 0–26.5 Hz. First differences multiply power by 4 sin²(π f / 53). Convert to covariance and use the [same 256-lag cosine taper and frequency bins](spectrum.py) as the data. The effective bandwidth is 1.84436 Hz. Repeating with twice the grid size and four replicas on each side checks convergence. Omitting all replicas changes the predicted band total by less than one part per billion under this filter model.
* Fit the [ten half-hertz bands](season_shape.csv) separately against the February cosine with an intercept. Sum twice their slopes. Negative differences stay in the sum.

The model assumes constant gain, resistance and filter response. It omits coil reactance, motion induced by electrical currents, mechanical thermal noise, amplifier noise, interference and nonlinear digitization. It estimates the expected spectrum of an ideal stationary signal. The measured estimates use available pairs and reject large jumps. The calculation does not simulate those cuts, telemetry gaps or the effect of small voltages on digital thresholds.

## Shape and earlier work

After fitting one nonnegative multiplier per shape to the later ten differences, flat voltage noise at the amplifier input captured 55.8% of their squared magnitude. Flat acceleration input passed through the mechanical response captured 70.1%, and [scaling the earlier background spectrum](season_shape.md) captured 73.5%. The score is one minus residual squared error divided by the sum of squared differences. The shapes share data and the fitted multiplier discards amplitude information. These scores cannot assign fractions of the signal to physical sources.

[Nunn et al. 2021, Fig. 6](https://iopscience.iop.org/article/10.3847/PSJ/abd63b) already identified a short-period noise peak near 4.5 Hz at Apollo 15 over 28 days. [Onodera 2024, Fig. 18](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JE008153) compared stations using January 1975 and mentioned a repeat over another interval. A [2025 conference abstract](https://meetingorganizer.copernicus.org/EPSC-DPS2025/EPSC-DPS2025-1579.html) describes longer-term work. These sources do not report the February comparison. A targeted search of indexed papers, abstracts and NASA and LPI reports can miss other analyses and unpublished records.

## Replay

[Script](resistor.py) · [Results](resistor.csv) · [Input and raw replay](season_shape.md#replay)

Run beside the existing season_shape.csv. Remove `--check` to regenerate the results.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B resistor.py --check
```
