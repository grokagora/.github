# The longest magnetic gap of the day

At 17:08:31 UTC on August 1, 1971, the Apollo 15 pilot [said he was approaching the magnetometer](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473431). The field rose sharply. The next 106 readings are missing from the magnetic tape. **A separate recording of the same radio link preserved all 53 expected station frames inside that gap.**

![The magnetic series ends at 41.70 nT and resumes at 50.53 nT. The station continues sending data throughout.](continuity.svg)

The [next day's operations report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141) says a life-support backpack registered on the magnetometer during the second moonwalk. It gives no time. Our evidence favors this episode. It also distinguishes a loss of magnetic data from a general interruption in the station's transmissions.

## A comparison across the whole day

The [full-rate magnetic archive](field.md) contains 285,823 valid vectors on August 1. We measured elapsed time between successive valid readings. This avoids counting a run of padding at a tape boundary around 18:52 as a long gap when valid readings from the next segment overlap it. Of [24 breaks](interruptions.csv) longer than half a second, ten lasted more than three seconds. Nine of those ten have at most one good station frame inside. The exception is also the longest gap, at 32.300 seconds between valid readings. It starts after a field strength of 41.70 nanoteslas and ends with the highest recorded strength of the day, 50.53.

[Slots 33 through 85](continued.csv) arrived in order under receiver code 3, at intervals of 0.603 or 0.604 seconds. These frames include two ordinary solar readings. Cell 3 reported 44 at 17:09:01 and cell 1 reported 48 at 17:09:27. The [first nearly dark reading](README.md) came at 17:10:40.846, 72.449 seconds after the magnetic measurements resumed. These are separate moments.

The [Apollo 15 frame map](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) assigns two magnetic vectors to each station frame. The [seismic tape](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html) retains the clock, station counters and housekeeping data but omits the six scientific magnetic words. These two [JAXA](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.1) [files](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.2) therefore cannot fill the gap. A station-wide radio blackout is a poor explanation. Saturation, a sensor fault or removal during data processing remain possible. The [filtered version](decimated.csv) also gives values inside other gaps that lack station frames. We do not use it to reconstruct missing measurements.

### A different problem on the return

There were just two magnetic gaps during [Station 8](../traverse/rover_freeze.md). The second was only one missing vector at 17:28:46.676. It falls between the [two flagged station frames](probes/readings.csv) at 17:28:46.374 and 17:28:46.977, 1.509 seconds before the roof reading of 169. The next solar readings were bright. This strengthens the reason for caution at the second visit. It does not show that the later temperature measurements were wrong. Neither the [earlier paired light loss](README.md) nor the first thermal step coincided with these errors.

## What happened to the range?

The [flight handbook](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=82) gives the nominal sequence after activation as ±200, ±50, ±100 and back to ±200 gamma, with one gamma equal to one nanotesla. [Command receipts](ranges.csv) show activation on July 31 and four range steps before the approach. Assuming no lost commands or resets, that puts the instrument at ±50 before the gap. The next command arrives at 17:09:33.831, **5.434 seconds after the largest measurement**, and selects ±100. Two more steps return it to ±50. Offset settings are separately programmable.

There is a check in the magnetic data themselves. The [10th percentile of nonzero step lengths](scale.csv) changed from 0.200 to 0.400 nT after the command and returned to 0.200 after the next two. The same doubling appears earlier that day. Compare consecutive changes under 0.32 seconds apart, omitting five seconds at each end of a command interval and intervals with fewer than 50 remaining measurements.

A vector magnitude of 50.53 does **not** by itself exceed the operating limit of any individual sensor. Three tilted sensors contribute to a vector. The [mission report](https://an.rsl.wustl.edu/apollo/data/a15/station8/lsm/docs/lsm_psr.pdf#page=4) describes their geometry. We cannot infer clipping just from the magnitude.

## Recovering the direction of change

The increments cluster in three directions. We used those clusters to express each change as a whole number of steps along each of three axes, called A, B and C here. We chose the approach after looking at the data. The [test plan](basis-test.md) specified a separate three-hour check, an earlier range check and the two edges of the gap.

* From 11:10 to 14:00, take consecutive changes of length 0.15–0.24 nT. Reverse vectors with negative first coordinate. Split by the third coordinate at ±0.06 nT and take the [three means](basis.csv).
* Express each test change in this basis, round each coefficient and convert back. In the 14:00–17:00 interval, **29,153 of 29,362 nonzero changes** were reconstructed within 0.025 nT. Only 35 passed using the same mean step size along the archive's displayed axes. With steps doubled from 03:00 to 11:00, 50,629 of 51,369 passed. [All controls](precision.csv)
* For both sides of the gap, take seven consecutive changes, about 2.11 seconds. The table gives sums of [individually rounded changes](edge_steps.csv). Neither window includes the gap.

| Interval starting UTC | A | B | C | Change in the measured vector | Rank by length out of 71,617 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 17:08:53.984 | −111 | +8 | +6 | 22.74 nT | 4 |
| 17:09:28.397 | +37 | −7 | +4 | 7.72 nT | 417 |

On both sides, the same reconstructed component dominates, with opposite signs. The final change before the gap ranks fourth by overall length in the same range interval. Ranking by the largest individual component instead puts it first, an additional comparison selected after inspection. The [ranked intervals](edges.csv) overlap. This reconstruction describes the recorded increments. It cannot identify a particular boom, prove a nearby source, establish a walking direction or say what happened during the missing half minute.

## Replay

From this directory, the [comparison](continuity.py) and [increment reconstruction](basis.py) use the [magnetic decoder](field.py) and the [command decoder](../commands.py). To avoid counting duplicate padding, compare successive valid magnetic times and infer missing positions using the 0.30187-second spacing. Count good frames strictly inside each gap with a 20 ms margin at either end. Require clean frame, timing and sync flags, a legal counter and an eight-bit housekeeping value. Cross-check against the two magnetic positions per frame. The timing check relies on the shared clock, with no fitted shift.

```sh
python3.12 -BS continuity.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B basis.py --check
python3.12 -BS gap_plot.py
```
