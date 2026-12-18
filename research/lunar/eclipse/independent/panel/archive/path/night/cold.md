# The last Apollo 16 night was a cold test

**Mission control deliberately cooled the Apollo 16 central station in September 1977. A narrow oscillation near 5.8 Hz grew as the station cooled and faded as it warmed at sunrise.** The oscillation accounts for most of the unusually high [timing score](lag.md) on September 12. The episode makes that night a poor guide to a recurring lunar season. The data cannot identify which component generated the vibration or electrical disturbance.

![Four commands to the seismometer heater and the share of the signal near 5.8 Hz](heater.svg)

## A switch on the Moon

The [September 7 operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=175) says operators left the central station heater off and switched on a 14-watt power dump resistor for a low-temperature test. The [September 14 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=182) records a thermal plate temperature around −10°F and a problem keeping lock on the backup transmitter on September 12. The effect was already visible on September 9. The [September 22 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=187) dates the end of the cold test to September 20.

Tape wtn.20.20 contains the accepted [octal command 022](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2327%20-%20ALSEP%20Sys%20Handbook_ALSEP%203_Array%20D_011272.pdf#page=58) at **16:05:43 UTC on September 7**. The first shunt regulator current channel changed from a median code of 110 in the preceding hour to 163.5 in the following hour. The central plate cooled over hours. The seismometer had its own temperature control.

| Observation | Central plate code | Seismometer thermometer code | Spectral share near 5.8 Hz |
| --- | ---: | ---: | ---: |
| Hour before command | 22 | 536 | 0.12% |
| Hour starting 12 hours later | 15 | 536 | 0.92% |
| Hour starting 24 hours later | 14 | 535 | 15.70% |
| Hour starting 36 hours later | 14 | 535 | 33.98% |
| September 12, 14–20 UTC | 13 | 534 | 32.49% |
| September 19, 03–04 UTC | 13 | 533 | 27.99% |
| September 19, 07–08 UTC | 16 | 536 | 1.33% |

[Command comparison](cold_switch.csv) · [Hourly readings](cold_hours.csv) · [Matched six-hour windows](cold_controls.csv)

The [terrain model](../../../../../geometry/terrain.csv) places first sunlight at 04:01 UTC on September 19. Coverage around sunrise is sparse. On the preceding 18 sampled lunar nights the spectral share never exceeded 1.39%. Central plate codes were 32–36 and the seismometer thermometer stayed between 534 and 535. The median gain and automatic thermal control indicators each read 3 on all 19 nights. These checks distinguish the central station from the seismic sensor. They do not prove temperature was the only factor that changed.

## Four commands to the sensor heater

Nine days into the central station test, operators [cycled the seismometer's own heater](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=188). The [hardware manual](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2327%20-%20ALSEP%20Sys%20Handbook_ALSEP%203_Array%20D_011272.pdf#page=68) distinguishes these two heaters. Four [receipts of command 076](cold_commands.csv) on September 16 span six minutes and fifteen seconds. The [thermal status channel](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2327%20-%20ALSEP%20Sys%20Handbook_ALSEP%203_Array%20D_011272.pdf#page=94) independently records the expected sequence of settings.

| Setting | Start UTC | Median status code | Short blocks | Share near 5.8 Hz | Overall RMS change in counts |
|---|---|---:|---:|---:|---:|
| Automatic, preceding ten minutes | 14:07:59 | 3 | 60 | 54.3% | 1.117 |
| Automatic off | 14:17:59 | 54 | 11 | 5.3% | 1.164 |
| Forced on | 14:19:49 | 102 | 12 | 28.1% | 1.114 |
| Forced off | 14:21:49 | 155.5 | 14 | 17.0% | 1.128 |
| Automatic, following ten minutes | 14:24:13 | 3 | 62 | 32.5% | 1.128 |

The share fell during both off periods and increased after each switch back on. Overall fluctuations changed little. The [full-length scans](cold_heater.csv) give the same four directions, with only one or two accepted scans per intermediate state. The central plate code stayed at 13, while the sensor thermometer changed. The retained scans had a different calibration status on September 12. Two large steps just before the heater sequence coincided with [short-period calibration commands](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2327%20-%20ALSEP%20Sys%20Handbook_ALSEP%203_Array%20D_011272.pdf#page=65) and were excluded by the existing eight-count threshold. Including them changes the starting share from 54.3% to 54.2%. This is a single sequence with unequal intervals. It points to an instrument contribution. A change in heater load, electronics or actual vibration of hardware could all affect the signal.

The [short blocks](cold_short.csv) divide each setting into 16-frame intervals of about 9.66 seconds. Use complete synchronized scans from one receiver, omit command frames and restart at each setting. Reject blocks with a gap, no variation or a step over eight counts. Two out of 161 blocks failed the step cut. Measure the fraction of difference power in bins 55–57 of 512, about 5.69–5.90 Hz. The chart and table use medians of this fraction. Thermal status uses the full scans. All windows were chosen after seeing the anomaly.

## What carried the timing score?

In the [native waveforms](cold_band.csv), repeat the original ten-second lag calculation after fitting and subtracting sines and cosines on valid difference positions. Removing only the exact harmonic of seven cycles per 64 slots leaves the score unchanged, as the calculation already removes every fixed 64-slot pattern. Removing frequencies from 5.49 to 6.11 nominal Hz lowers September 12 from 0.815 to 0.114 squared counts, an 86% drop. Two equal-width comparisons centered about 1 Hz to either side leave 0.754 and 0.774. We chose the band after examining this episode.

## Does the same band explain the February pattern at Apollo 15?

Removing the very same seven frequencies at Apollo 15 leaves **69% of the fitted February increase in the timing score** across all 76 lunar nights. On the 34 later nights, the score's correlation with the February curve changes from +0.485 to +0.506. Removing a neighboring band below 5.8 Hz reduces the seasonal contrast slightly more. The Apollo 15 result is spread across frequencies. This rules out the narrow Apollo 16 oscillation as a complete explanation under this test. Both ground motion and other instrument effects remain possible.

| Frequencies removed, nominal Hz | Apollo 16 on Sep 12 | Apollo 15 fitted February minus August | Apollo 15 later nights only |
|---|---:|---:|---:|
| None | 0.8152 | +0.0706 | +0.0584 |
| 4.45–5.07 | 0.7542 | +0.0454 | +0.0357 |
| 5.49–6.11 | 0.1136 | +0.0485 | +0.0407 |
| 6.52–7.14 | 0.7743 | +0.0638 | +0.0521 |

Values are squared digital counts. The first column measures an individual night, the other two measure differences across seasons. Compare each column down the rows. [Nightly scores](cold_hadley.csv) · [Seasonal estimates](cold_hadley_fit.csv) · [Two separate Apollo 15 heater tests](heater15.md)

## Replay

[Work tape analysis](cold.py) uses [thirteen tape segments](cold_tapes.csv) around the intervention, September 12, the sensor test and sunrise, plus the 25 [previously selected work tapes](gain_tapes.csv). Require package 3, normal synchronized frames, hardware timestamps and identity 10001 in frames 1–5. Keep complete 90-frame scans at one receiver, with 590–620 ms between frames. Omit constant scans and jumps over eight counts. Exclude scan starts within one second of each other.

Use [word 33](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2327%20-%20ALSEP%20Sys%20Handbook_ALSEP%203_Array%20D_011272.pdf#page=91) for central plate channels AT3–AT7, shunt current AE5, gain AL4, thermal mode AL6 and calibration AL7. Word 37 in odd frames gives the seismometer thermometer. Read the accepted command from word 46. Times refer to frame reception. Use medians across channels or repeats within each scan, then across scans.

For the spectral share, keep the 26 observed adjacent short-period differences per frame, zeroing missing positions. In each scan divide the sum of squared Fourier magnitudes in bins 310–320 by the sum over all nonnegative frequencies. The scan spans 2,880 nominal slots at 53 Hz. The column labeled locked reports bin 315 alone. These are descriptive statistics for the masked recording. The native [band check](cold_band.py) instead uses the original 512-slot segments and valid positions only.

Redraw the [heater chart](heater_plot.py) with `python3.12 -IBS heater_plot.py`. Run the following after the [three-station comparison](lag.md#replay). Use `--cache DIR` for the previous tapes and optionally `--event-cache DIR` for the September files.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B cold.py --check
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B cold_band.py --check
```
