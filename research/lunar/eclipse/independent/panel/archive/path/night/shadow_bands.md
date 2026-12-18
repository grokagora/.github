# When the Sun disappeared at Apollo 15

**During five eclipses that completely blocked the Sun at Hadley, the balance between two frequency bands changed most in the hour around deepest shadow.** Relative to nearby daylight and matched hours a lunar day earlier and later, power at 3–8 Hz nearly tripled compared with power at 10–26.5 Hz. All five showed an increase in that ratio.

The [earlier eclipse search](../../../../../README.md) already showed a change in broadband fluctuations. This [follow-up plan](shadow-band-plan.md) asked whether the same frequencies that stand out in the [annual signal](ground.md) responded to the rapid loss and return of sunlight. We fixed the comparisons locally before calculating them. The dates and prior search results were known.

| Complete local eclipses | 3–8 Hz power | 10–26.5 Hz power | Ratio | Dates with higher ratio |
|---|---:|---:|---:|---:|
| Half-light on the way in | +177.7% | +85.2% | +50.0% | 5 of 5 |
| Deepest shadow | +351.1% | +51.8% | +197.1% | 5 of 5 |
| Half-light on the way out | +188.6% | +105.8% | +40.2% | 3 of 5 |
| Both edges combined | +183.1% | +95.2% | +45.0% | 4 of 5 |

Removing each date in turn gave an increase of 28.0% to 59.6% for both edges combined. Avoiding telemetry harmonics gave +52.1%. Keeping just the quieter half of each hour gave +82.0%. The secondary, central-hour estimate remained +184.0% to +210.6% across omissions. These are changes in recorded digital power. Ground displacement could change by a different amount.

For the three partial local eclipses that crossed half-light, the combined edge ratio **fell 14.2%**. The increase was 43.6% in the lower band and 67.4% in the higher band. All three ratios fell, although one pair of one-hour edge windows overlaps. The partial events span different degrees of shadow. The plan specified a central-hour measurement only for complete local coverage.

## What this tells us about temperature

The transition was substantial. [Independent temperature records from June 1974](../../../../../catalog/sources.md) show one exposed cable cooling by about 202 K and warming again. [Solar cells](../../../../README.md) timed the loss of light. The instruments, exposed cables, lander and surface all experienced the shadow. Cooling can produce motion in equipment as well as soil. A shared response in the 3–8 Hz band alone cannot identify its source.

[Two partial eclipses at Apollo 17](shadow_wave.md) offer a separate way to test whether some energy traveled across the ground. The two sites differ, and a few hours of daytime cooling do not reproduce the thermal history of a long lunar night.

## Method and replay

[Local times and controls](shadow_schedule.csv) · [Powers and waveform hashes](shadow_bands.csv) · [Per-event log changes](shadow_contrasts.csv) · [All comparisons](shadow_summary.csv)

Use [station-specific contacts](../../../../../geometry/contacts.csv) and the [same geometry kernels](../../../../../geometry/README.md) to find the instant on each adjacent lunar day with the same subsolar longitude as the local eclipse maximum. Copy the eclipse offsets to those days. This matches the Sun’s local hour angle at the center. Latitude and distance still vary. For each half-light instant compare a centered hour with an hour of full daylight 30 to 90 minutes outside the nearest contact. For the peak hour use both outer hours equally. Compute all changes on logs. Subtract the mean log change across available adjacent controls and average across eclipses with equal weight. Convert the result back to a percentage.

The complete dates with coverage were January 30, 1972, June 4 and November 29, 1974, and May 25 and November 18, 1975. August 6, 1971 lacked usable coverage in three of five hours. June 4, 1974 was a partial eclipse globally and complete locally. The partial dates were July 26, 1972, January 18, 1973 and April 4, 1977. The last date had only the earlier matched control. Every other retained date had both.

Use the [regular ten-second blocks and valid-pair spectrum](spectrum.md), excluding blocks with jumps over eight counts. Require 180 usable blocks in each contributing hour. A 0.964-second overlap across the end of 1971 in a control recording was removed from both traces. For the quiet comparison keep the lower half ranked by the mean squared change over valid adjacent readings. The telemetry check excludes bins within two frequency steps of harmonics of 53/32 Hz.

Run in this directory. The [scheduler](shadow_schedule.py) uses the declared dependencies. The [reader](shadow_bands.py) requests about 46 MiB of XA S15 SHZ miniSEED from [EarthScope](https://service.iris.edu/fdsnws/dataselect/1/). Use Python 3.12 with NumPy 2.5.5 and ObsPy 1.5.2 for that step and the [comparisons](shadow_contrast.py).

```sh
uv run --script shadow_schedule.py --check
python -B shadow_bands.py --check
python -B shadow_contrast.py --check
```
