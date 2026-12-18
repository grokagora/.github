# A yearly rhythm in 76 lunar midnights

**For six years after Apollo 15, the short-period seismometer at Hadley tended to record larger fluctuations around February.** This pattern shows up even in the middle of the long lunar night. We can reproduce it from the original digital counts without adjusting the station clock. We do not know how much came from the ground, the sensor or the electronics.

[Could seasonal heating make the Moon shake?](stress.md) Two eclipses at Apollo 17 showed stronger matches at the delays expected for waves in the soil. At Apollo 15 the known thermal events were a poor match for the yearly change.

[Did the ground shake more around February?](ground.md) The background rose while the response to 630 calibration steps stayed roughly flat. A [comparison with separate geophones at Apollo 17](ground_array.md) recovered a known wave delay but found little agreement with Hadley.

[We published 204 predictions before requesting the hourly clips](between.md). The yearly forecast beat the time-of-night baseline on 21 of 31 qualifying lunar nights. The change in frequency balance survived even in the quietest quarter of each hour. [Sunset timing](profile_shift.md), [a digitizer fault](bit_control.md), [resistor noise](resistor.md) and [shared signals between sensors](coherence.md) narrow the possible explanations.

[Can the instrument tell which side of midnight it is?](dial.md) One cutoff classified 142 of 144 usable hours taken 3½ Earth days before or after midnight. An error in the wider search exposed [a repeating signal that paused for three minutes between two motor commands](leveling.md).

[Four pauses during a 1975 leveling incident](servo.md) help explain the earlier motor signal. Separately, [a forecast across lunar midnight](crossover.md) beat a 27.32-day wave on 26 of 34 later nights. [Removing hours near commands](crossover-control-results.md) showed where the seasonal prediction breaks down.

[How the timing test started](early.md) · [Station clock and processor temperature](clock.md) · [Which frequencies changed](season_shape.md)

[A yearly curve fitted to the first 42 lunar midnights](forecast.md) reduced prediction error by 25% on the next 34 compared with using the earlier average. [Sunlight during the preceding lunar day](illumination.md) peaks in the same season. The [frequency comparison](power_ratio.md) and [matched instrument readings](offset_pairs.md) narrow the possible explanations.

[An eight-minute cycle appears to come from a heater in the ion detector](side.md). That explains a feature of station power. The yearly pattern remains open.

![Six consecutive August–October to January–March comparisons of short-period variations in native digital counts](season.svg)

[Inspect all 76 native measurements](midnights.csv) · [See the prediction written before retrieving the earlier nights](https://github.com/grokagora/.github/blob/ed3c446/research/lunar/eclipse/independent/panel/archive/path/night/test.md) · [Read the missing-data amendment](test.md) · [Return to the astronaut study](../README.md)

## Did a changing electrical load cause the rhythm?

[A roughly eight-minute cycle in diverted current](shunt.md) all but disappears between the last two samples surrounding the March 1977 shutdown of the ion detector and pressure gauge. The February increase is similar at both high and low current on the 69 earlier nights.

## Why was the last Apollo 16 night different?

Engineers [cooled the central station and cycled a sensor heater](cold.md). A strong oscillation near 5.8 Hz rose and fell during the tests. Removing that band reduces the September 12 timing score at Apollo 16 by 86%. At Apollo 15, about 69% of the fitted February difference in the timing score survives the same filter. [See the two short Apollo 15 tests](heater15.md).

## Can random errors reproduce it?

[Adding one-count errors](readout.md) at random made the record noisier but produced a different pattern across neighboring readings. A timing measure using disjoint pairs still rises around February at Apollo 15. [Comparison across sites](lag.md) showed that one late night accounted for most of the apparent opposite effect at Apollo 16 on this measure.

## Does it depend on when the night starts?

Across 42 nights, [measuring from sunset](twilight.md) leaves a February increase of 8.9–10.7% at Apollo 15. On [54 dates with simultaneous coverage](transfer.md) the ratio of Apollo 15 to Apollo 16 readings increases 21.0%. When we compare [each site at its own midnight](local_clock.md), the difference shrinks and the direction at Apollo 16 alone becomes uncertain.

## Even the quiet intervals follow the calendar

Across [70 lunar nights](quiet.md) the 10th percentile of short-period changes has a fitted February increase of 9.4% over August at lunar midnight. It also rises two days earlier and two days later. The same signs repeat in the late part of the record. A few exceptionally loud events are a poor explanation. Removing a [repeating electronics effect](mux.md) leaves a 10.5% increase in the typical reading on the original 76 nights.

A separate [test of sampling schedules](sampling.md) used 147 additional six-hour windows. With the same budget of 60 ten-second blocks, spreading them over six hours gave a smaller median estimation error than taking ten consecutive minutes in every window. The distributed method won 87.6% of individual comparisons. In [new recordings at Apollo 14 and 16](transfer.md#can-ten-minutes-stand-in-for-six-hours), it won 273 of 274 windows and 79.7% of individual comparisons.

## Does it survive a change of instrument?

**Only part of the prediction held.** Decoding the [original tapes by receiving station](receivers.md) gives a fitted February increase of 8.6% over August after comparing within the same tracking IDs and rejecting large jumps. The [second vertical sensor at Hadley](axes.md) fails to reproduce the February pattern across both operating modes. Its frequency range covers only part of the suspected signal. The seasonal change in the short-period counts is more secure than any explanation of its origin.

## What changed when we checked the hardware?

**The signal differs across landing sites.** In [62 simultaneous windows](controls.md), Apollo 15 showed a fitted February fluctuation about 12% larger than August. The association with a February peak was positive within each calendar year from 1972 through 1977, including after excluding blocks with jumps over eight counts. Apollo 14 showed little consistent association and Apollo 16 leaned the other way. These are measurements in digital counts from the same archive.

* [An unintended command](heater.md) disabled automatic thermal control for about 64 hours. After mission control restored it, the seismometer thermometer stayed at the bottom of its range for about 46 more hours. Excluding that midnight barely changes the correlation.
* [The station's gain indicator](gain.md) was in the 0 dB range for 26,744 of 26,746 readings across all 76 windows. Adjusting for calibration status reduced the correlation in the first nine nights from .725 to .485. The later correlation held at .666.
* [Houston's calibration pulses](calibration.md) changed over the mission. Their amplitudes had little overall association with the February curve. A comparison through 63 pairs of opposite switches found a median difference of about 1.3% in background fluctuation.
* [A separate heat-flow experiment](controls.md#a-separate-experiment-on-the-same-patch-of-moon) recorded annual peaks in surface temperatures roughly two months later. The same-night correlations with the short-period signal were close to zero.
* [Removing the repeating 32-slot waveform](spectrum.md) leaves the association. Large jumps matter in the final year, where the comparison between two three-month groups can change sign.

## Reading the instrument in darkness

Grok Signal proposed looking for an Earth-year pattern after subtracting the familiar lunar day. Its first comparison pooled each station's entire day and suggested one site was unusual. We asked it to separate the dark interior of the night from twilight, check individual years and attack the result with data coverage and outlier tests. A second analysis here used the actual direction to the Sun at all three sites. Apollo 16 also has a weaker pattern in darkness, with a much later maximum. The evidence no longer supports uniqueness to Apollo 15.

The archive’s column called energy is the median of the root mean square change between successive short-period readings in ten-second blocks. That statistic measures fluctuations in instrument counts. Calling it seismic energy in joules, a count of moonquakes or a measure of how violently the ground shook would be wrong. [Coarse digitization matters at Apollo noise levels](https://iopscience.iop.org/article/10.3847/PSJ/abd63b).

### An earlier prediction and a second way to measure it

We used the JPL DE440 ephemeris to find the hour closest to minimum solar altitude for every night from August 1971 to September 1977. We requested the six hours around each one from the [XA seismic archive](https://iopscience.iop.org/article/10.3847/PSJ/ac87af). We fixed a one-year cosine peaking on February 1 and predicted that the earlier nine nights would follow it. The comparison uses the log of the median fluctuation in each six-hour record. It does not subtract a separate annual mean.

Our initial rule required whole ten-second blocks. **It failed on every night.** The short-period channel contains regularly spaced missing slots even in good recordings. Before any usable score, we [amended the rule](https://github.com/grokagora/.github/blob/e2e04c9/research/lunar/eclipse/independent/panel/archive/path/night/test.md) to use only directly adjacent valid samples in each 530-sample block. The [original amendment](test.md) described the gap spacings as alternating. The [telemetry format](https://darts.isas.jaxa.jp/missions/apollo/data_correction.html) and the samples show four gaps per 32 slots, spaced 11, 11, 5 and 5 slots in cyclic order. The code used the observed mask throughout. Of 529 possible differences, about 397 survive the regular pattern. We required at least 390, positive variation and at least 1,080 qualifying blocks per night. All 76 recordings passed. We never took differences across a missing value.

| Interval | Nights | Correlation with the fixed February curve | Cap each change at two counts | Count only changes of exactly one |
| --- | ---: | ---: | ---: | ---: |
| Aug 1971–Apr 21 1972 | 9 | 0.725 | 0.725 | 0.685 |
| Apr 22 1972–Dec 1974 | 33 | 0.547 | 0.524 | 0.499 |
| Jan 1975–Sep 1977 | 34 | 0.671 | 0.615 | 0.511 |

For the first comparison, January–March 1972 had a median of 0.643 counts versus 0.582 in August–October 1971, a 10.3% increase. These are only three observations per group, covering part of a single cycle. Extending that comparison across the five remaining years is exploratory. The last pair was nearly tied at +0.1%. The two later intervals reuse time periods that led to this hypothesis, with a different measurement method. Only the earlier comparison tests a separate period.

The [single-count measure](steps.csv) is the fraction of all valid adjacent pairs that differ by exactly one, summarized by the median over eligible blocks. In the last 34 nights the correlation was 0.659 after adjusting for the typical digital offset, and 0.669 after separately adjusting for how close the block average was to an integer. A few spikes or a simple offset drift are poor explanations. The dependence on very small changes makes a sensor effect plausible.

### The search that led here

We used [half-hour summaries from April 1972](../../../../../earlier.csv.gz) and [January 1974 onward](../../../../../halfhours.csv.gz). We retained all 180 ten-second blocks per half-hour or rejected that half-hour. We calculated the median log reading in 48 bins of local solar time using 1972–74. We subtracted this baseline and grouped the remaining fluctuations into individual lunar nights with the Sun at least 20° below the horizon. We excluded eclipse dates and adjacent UTC dates, then required 120 complete half-hours per night. The timing comes from [the site's solar geometry](../../../../../geometry/README.md).

The fitted annual wave uses 1972–74. Each year's mean is subtracted from the outcomes, including the later years, so the scores compare seasonal shape retrospectively. There is no live forecasting claim. The fixed February test above avoids that subtraction. The [full sensitivity table](annual.csv) includes daily results, daylight, twilight, alternative depths of night, trends and all three sites.

| Site | Earlier nights | Later nights | Correlation in 1975–77 | Approximate month of maximum in the training fit |
| --- | ---: | ---: | ---: | --- |
| Apollo 14 | 33 | 30 | −0.126 | January |
| Apollo 15 | 33 | 34 | **0.601** | January |
| Apollo 16 | 33 | 34 | 0.426 | August |

At Apollo 15 the peak moved from about January 25 in the earlier fit to February 19 in a separate fit to the later values. Removing within-year linear trends from both the wave and the outcomes left a correlation of 0.469. With year offsets removed from both, 21 of 1,404 rotations of the later nights within their calendar years matched or exceeded the aligned score. Calendar boundaries, serial dependence and the number of hypotheses tried make that a sensitivity check. We assign no discovery probability to it.

## What might be driving it?

* **Station temperature.** We retrieved [56 daily engineering tapes](thermal.csv) with nominal duration up to 26 hours covering the selected midnight. The early archive ends in February 1976 and no qualifying tape covered May 2, 1973. [JAXA](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) assigns the sensor temperature to word 37 of odd frames. [Median raw readings](temperatures.csv) use available data within the same six hours, including shorter coverage near file edges. The February correlation fell from 0.613 to 0.599 after removing a linear dependence on this channel from both quantities. Excluding two unusual medians, 0 and 303, left 0.587. The sunshield channels spanned only two or three codes. Simple temperature adjustments leave the pattern unresolved. The new [gain check](gain.md) extends coverage to all 76 nights. A [stray command in September 1974](heater.md) explains the zero. Removing this night leaves a February correlation of .609 across 75 nights. The thermal mode flag records whether automatic control was active. It cannot give us the heater duty cycle.
* **Sunlight from the preceding lunar day.** A flat-surface model integrates the positive sine of solar elevation weighted by inverse squared distance. It ignores terrain and thermal inertia. [Previous illumination](dose.csv) tracked the 34 later Apollo 15 night residuals at r = 0.628. The following daylight also tracked them at 0.452. Shared seasonality can generate both. This comparison cannot establish that the station retained heat.
* **Which year?** Grok suggested 346.62 and 365.24 days as competing periods. With an intercept and two harmonic coefficients fit in 1972–74, the [comparison](periods.py) gives later correlations of 0.546 and 0.671 respectively for native counts. The annual period does better on these dates. Six years are too short to identify a unique driver.

A [3–8 Hz pulse comparison](calibration.md#could-a-narrower-change-be-hiding-in-the-pulse) found no consistent February increase in the test response either. The remaining question is whether local vibration or changes inside the short-period instrument dominate the signal.

## Reproduce

The expanded checks have their own replay instructions for [the simultaneous stations and thermometers](controls.md#replay), [gain and switch states](gain.md#reproduction), [paired calibration tests](calibration.md#replay) and [frequency analysis](spectrum.md).

Run from this directory using Python 3.12, curl and uv. The scripts use the [existing kernel checksums](../../../../../geometry/eclipse.py) and the [JAXA tape format](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html). For a quick offline check of the recorded correlations run `python3.12 -IBS ../check.py`. The raw replay writes midnights.csv including SHA-256 digests. Compare it to the committed file before running the step checks. The first run downloads roughly 100 MB of short-period samples and 560 MB of engineering data plus the ephemeris kernels.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 --with spiceypy==8.4.0 python -B dates.py
uv run --python 3.12 --with obspy==1.5.2 python -B raw.py
git diff --exit-code -- dates.csv midnights.csv
uv run --python 3.12 --with obspy==1.5.2 python -B steps.py --check
uv run --script night.py --check
uv run --script dose.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B periods.py
uv run --python 3.12 --with numpy==2.5.5 python -B temperature.py
python3.12 -IBS chart.py
```
