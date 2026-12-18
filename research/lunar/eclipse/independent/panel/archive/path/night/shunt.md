# The eight-minute cycle that vanished

**An Apollo 15 power monitor showed a regular cycle at all 69 sampled lunar midnights through February 1977. It faded by at least 96% on the final seven nights.** On the earlier nights the seismometer's February increase appears at both high and low shunt current.

[A test on six more recordings](side.md) connects this cycle to a thermometer inside the ion detector. The power change fits its four-watt heater.

The cycle lasted about 465–494 seconds. The shunt monitor records how much current the station diverts as its power demand changes. It continued through the [1974 seismometer heater failure](heater.md). On March 12, 1977, operators [shut down the ion detector and cold cathode gauge](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=67) because reserve power was running low. We checked the detector's own frame counter in a separate telemetry word. It advanced by one in 196,009 of 200,711 eligible pairs across 12 available nights before the March shutdown and just 5 of 106,299 pairs afterward.

| Lunar midnight | Cycle amplitude in shunt counts | Detector counter steps / pairs |
| --- | ---: | ---: |
| September 16, 1974 | 9.47 | Counter unavailable |
| February 18, 1977 | 9.19 | 12,992 / 13,407 |
| March 19, 1977 | 0.23 | 4 / 18,352 |

One plausible source is the ion detector’s temperature-controlled heater. Its [engineering report, section 5.1.10](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Final%20Rep_ALSEP_SIDE_CCGE_Vol%201.pdf#page=90) describes a thermistor switching the operational heater. [Table 5.1.10 A](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Final%20Rep_ALSEP_SIDE_CCGE_Vol%201.pdf#page=92) gives a four-watt nighttime heater load. We have no direct heater-state measurement in this comparison. The timing suggests a connection to the detector package. The power monitor covers the whole station and observations are a month apart. We cannot identify the exact switch responsible.

## Does changing power demand explain the annual pattern?

Across 69 matched nights the fitted February increase over August in short-period fluctuation was **9.2% at high shunt readings and 9.7% at low readings**. Narrower ranges gave 8.9% and 9.8%. Both contrasts were smaller on the 27 matched nights from 1975 onward, at 5.9% and 6.8% with the original ranges. Simply sampling these two states in different proportions looks unlikely to explain the result. Across all 76 nights a linear adjustment for central plate temperature changed the increase from 10.26% to 10.27%. Neither test excludes other electronics or mechanical effects.

[Nightly measurements](shunt.csv) · [Fits](shunt_fit.csv) · [Code](shunt.py)

## Replay

Take the [clean receiver scans](receivers.md#methods-and-replay). Read [AE-5 in frames 8 and 44](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEPTapeDescription.pdf#page=181) of word 33. Clip the readings to 22 counts either side of the nightly median, subtract their mean and calculate twice the absolute mean Fourier coefficient using reception times. Search 440–510 seconds in half-second steps. The largest amplitude was 7.46–9.75 counts before shutdown and 0.10–0.23 afterward. The maximizing period has little meaning when amplitude is low.

For the state comparison use unclipped readings. Both must fall within four counts of the rounded nightly 95th percentile or both within four counts of a point 15 counts lower. Repeat within two counts. Require 20 scans per state. Fit log median scan RMS against the February cosine. For the temperature adjustment remove the linear association of both variables with the median of AT-3 through AT-7, calculated across sensors then across scans. Period and state ranges were chosen after inspecting the data.

Of the two tape formats used here, only work tapes include the [SIDE counter](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=195). Count advances modulo 128 in the low seven bits of even-frame word 15. Use consecutive synchronized even frames from the same receiver 1.18–1.24 seconds apart in each six-hour window. Zero pairs means unavailable.

Run after the receiver check, optionally adding `--cache DIR`.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B shunt.py --check
```
