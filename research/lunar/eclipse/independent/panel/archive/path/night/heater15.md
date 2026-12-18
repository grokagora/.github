# Two Apollo 15 seismometer heater tests

The [September 22 report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP_Performance_Summary_Reports_1977.pdf#page=188) dates the Apollo 15 test to September 19, 1977. The [work tapes](heater15_tapes.csv) also show a matching sequence ten days earlier. Both tests cycled the seismometer through four thermal modes in about five minutes. Neither produced a large, sustained increase near 5.8 Hz in the following hour.

| Command interval UTC | Scans before → after | Thermometer code | Short-period RMS, counts | Share near 5.8 Hz |
| --- | ---: | ---: | ---: | ---: |
| Sep 9, 14:42:44–14:48:04 | 61 → 52 | 531 → 519.5 | 0.730 → 0.812 | 2.71% → 2.97% |
| Sep 19, 14:08:23–14:13:53 | 60 → 63 | 523 → 511 | 0.412 → 0.415 | 0.86% → 0.95% |

Medians compare the hour before the first command with the hour after the last. The [10, 30 and 120 minute comparisons](heater15_windows.csv) show sensitivity to window length. At 120 minutes both spectral shares fall. Coverage is uneven and the median AL-7 calibration indicator changes on September 19. These short tests cannot rule out a delayed effect from prolonged cooling of the [Apollo 16 central station](cold.md).

## Replay

Read package 2, word 46 equal to 125 for accepted octal 076. [All eight commands](heater15_commands.csv) fall between changes of [AL-6 in frame 39, word 33](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=378). Each sequence runs from 4 through 55, 105 and 158–159 back to 4. DL-07 is the median of odd-frame word 37. Use [complete scans](receivers.md#methods-and-replay) for mode changes. For window medians omit scans with jumps above eight counts and use the [same adjacent differences and Fourier bins 310–320](cold.md#replay) as Apollo 16.

```sh
uv run --python 3.12 --with numpy==2.5.5 python -B heater15.py --check
```
