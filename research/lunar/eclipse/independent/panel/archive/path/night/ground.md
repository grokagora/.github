# Did the ground at Apollo 15 shake more around February?

**We can see the seasonal change in the recordings. We still cannot say how much of it came from the ground.** The most useful clue came from a device inside Apollo 15’s seismometer. Controllers on Earth could move its suspended mass with a coil. That gave us a way to ask whether the instrument itself became more sensitive.

[Thermal stress and the eclipse tests](stress.md) compare known events, buried thermometers and the travel times between four Apollo 17 geophones.

## The self-test

If the instrument simply amplified everything more around February, a steady test input should also register more strongly. We found **630 usable calibration steps** near 75 lunar midnights. The background power at 3–8 Hz rose a fitted **28.6%** from August to February. The self-test response changed by **−2.6%**, with a resampling range of −10.0% to +5.2%.

![Three comparisons of the background and the seismometer’s response to calibration. The gap narrows when the measurements are only minutes apart.](coil.svg)

- [The midnight test](coil.md) compares 315 pulse pairs with the six-hour recordings from the same lunar nights. The nearest pair was typically 45 Earth hours from midnight.
- [Removing known events](event_mask.md) and 30 minutes on either side left 67 nights with both enough clean data and a calibration measurement. The background rose 33.3% and the calibration response changed by −1.6%. This [combined check](ground_joint.csv) followed inspection of both tests.
- [Moving the comparison to within minutes of the commands](coil_neighbors.md) gave a smaller difference. The background rose 17.7% and the test signal changed by −1.6%. Their ratio rose 19.6%, with a resampling range from **−1.0% to +42.9%**. Equal changes remain plausible on that timescale.

These comparisons weaken a slow sensitivity change that affects both inputs equally. The current driving the coil could vary, and the gain switch also changed the calibration input. [The recorded gain setting](gain.md) was stable at nearly every usable midnight reading. Neither test rules out noise generated inside the station, changes in its contact with the soil or a response that differs between strong pulses and faint motion.

## Looking for a second witness

**At Apollo 15, a spacecraft crash gave us a known example of ground movement.** Using [NASA impact times](https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_impact.html), we measured how the two vertical instruments lined up after the Apollo 16 upper stage struck the Moon. The [same timing pattern](impact.md) recurred after two Apollo 17 impacts. In 175 other hours, the [strongest match](impact_validation.md) started seven minutes after a cataloged meteoroid impact on April 30, 1976. Six of the twenty closest matches lined up with cataloged events, compared with two after shifting one recording.

That comparison works best below 2 Hz. Even the rocket impacts produced little repeatable agreement near 3 Hz, and the second sensor cannot resolve most of the band from 3 to 8 Hz. A failure to see the annual signal on it tells us very little about the ground.

**At Apollo 17 we could look for waves in the right band.** Two geophones reproduced a [known surface-wave delay](https://doi.org/10.1029/2024EA003742) of about 1.39 seconds in 40 hours shared with Hadley. The delayed match was about 4.5 times as strong as a time-shifted comparison in the average record. Its strength tracked Hadley’s frequency balance poorly across just eight nights (correlation +.08). An apparent agreement in the two sites’ power ratios depended heavily on one August night. [See the delay curves, timing controls and limitations](ground_array.md).

**Apollo 14 and 16 also recorded many of the same hours.** We removed seasonal sine and cosine terms and the effect of time of night, then excluded the [Apollo 16 cold test](cold.md). Across 136 common hours on 25 nights, the remaining 3–8 Hz log power at Apollo 15 correlated +.027 with Apollo 14 and −.121 with Apollo 16. The stations showed little sign of rising together hour by hour. This check removes a shared annual variation by design. [The separate seasonal fits](between_sites.md) were too uncertain to establish a difference between the sites.

## What might cause it?

Heating and cooling could cause tiny fractures or movement in the surface, alter the contact between the instrument and soil, or affect the instrument itself. [Sunlight during the previous lunar day](illumination.md) peaks in the right season. [The buried thermometers](thermal_band.md) provide a more direct check. Once the model knew the season, time of night and long-term trend, adding the previous day’s cooling at 35 cm depth improved prediction error by only 0.07%. The second probe gave no improvement. Neither measured the exposed surface directly beside the seismometer.

The evidence so far is consistent with a process local to Hadley. We cannot yet choose between local ground motion, changing contact and internal noise. A decisive observation would be a second local sensor that resolved 3–8 Hz and recorded the same changes with a delay consistent with travel through the soil. The separate array at Apollo 17 establishes what that kind of evidence looks like at another site.

## Methods and checks

The [earlier forecast](between.md) tested a February peak on different hours. The percentages above describe changes in power in the digital recordings. The monthly contrasts come from a fitted annual curve with a fixed February peak. The exact period is [still uncertain](crossover.md). These comparisons reuse many nights and share systematic uncertainties. None of the resampling ranges accounts for the choice of frequency band across previous studies.

Three Grok bots reviewed the instrument limits, tidal and event explanations, and agreement across stations. The instrument review identified a known impact as a useful control. The orbital review flagged a buried thermometer association that needed checking across probes and time windows. We independently recalculated the station comparison. The largest unexpected high-frequency association, −.410 between Apollo 15 and 16, weakened to −.126 after adding linear drift. Different analyses of the same archive do not count as separate instruments.

For the additional [station fits](ground_sites.csv), start from the three-station comparison, give the two sides of each night equal weight, and compute weighted correlations of the fitted residuals. The [combined test](ground_joint.py) uses the 30-minute catalog exclusion, 1,080 surviving ten-second blocks per night, the median log calibration response, calendar-year baselines and the same within-year resampling as the coil test. Removing one year at a time leaves the fitted background-to-step change between +30.7% and +43.9%. Use Python 3.12 with NumPy 2.5.5 and ObsPy 1.5.2. The individual studies above link their waveforms, plans, extraction code and verification commands.

```sh
python -B ground_sites.py --check
python -B ground_joint.py --check
python -B coil_plot.py --check
```

[Back to the 76 lunar midnights](README.md)
