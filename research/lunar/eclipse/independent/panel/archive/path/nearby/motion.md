# Three radio calls and three minutes of strong vibration

The pilot [announced his approach to the magnetometer](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473431), [asked about the bubble level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643) and later [reported checking the central station](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475430). The three UTC minutes containing those calls have the largest typical changes in the three long-period seismic channels during the 321 minutes we searched. One minute lacked coverage.

| August 1, 1971 UTC | Radio time | Median change in counts | Rank of 320 | Frames touching a limit |
| --- | --- | ---: | ---: | ---: |
| 17:08 | 17:08:31 | 69.09 | 2 | 32 of 99 |
| 17:09 | Highest recorded field at 17:09:28 | 26.90 | 12 | 0 of 100 |
| 17:10 | 17:10:43 | 88.01 | 1 | 20 of 99 |
| 17:28 | 17:28:30 | 63.02 | 3 | 0 of 97 |
| 17:29 | Following minute | 58.57 | 4 | 10 of 99 |

[All minutes and sensitivity tests](motion_minutes.csv) · [Five-second grid of rolling values](motion_trace.csv) · [Magnetic and optical timeline](../README.md)

These are retrospective ranks. The three calls and two [station windows](../../traverse/transfer.md) were already in the study. We inspected the long-period records around the visits before choosing the statistic and trying several window lengths. A probability based on three random minutes would be misleading.

The [mission science report](https://an.rsl.wustl.edu/apollo/data/a15/station8/pse/docs/pse_psr.pdf#page=5) already describes seismic detection of crew activity. These channels provide a separate physical measurement around the visits but share the telemetry link. The other astronaut and drill were also active. A single station cannot identify which person or equipment produced the vibration. The [solar drop](../probes/README.md) occurred only at the first station check.

## How the ranking works

Use the [JAXA PSE deployment tape](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.1) from 12:45 through 18:06 UTC, the same interval used for the earlier light search. Assign frames by recorded time at frame start. Recover four consecutive readings per axis per frame from [the Apollo 15 word map](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) and [the tape layout](https://darts.isas.jaxa.jp/missions/apollo/format/PSE_Tape_Format.html). Remove bad tape, clock, sync, data-rate and bit-error flags, illegal slot numbers and out-of-range housekeeping or command words.

For each valid frame, take three successive differences on each axis. Compute the root mean square of the nine changes. The minute score is the median frame value. Require 90% of the nominal 99.375 frames, or at least 90. Only 13:20 failed, with 79. Reducing the floor to 60% admits all 321 minutes and leaves the top three unchanged. The counts reflect the sensor, gain and sampling. They are unsuitable for inferring physical energy or distance to a source.

The [instrument table](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB.pdf#page=378) and [gain commands](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=70) distinguish the long-period channels from short-period amplification. All 355 accepted horizontal gain readings in slot 23 were 52 or 53 (−10 dB), and all 354 vertical gain readings in slot 38 were 3 (0 dB). No accepted long-period gain commands 063 or 064 appeared.

## What changes the result?

* **Window boundaries.** The [two highest nonoverlapping 60-second windows](motion_peaks.csv) on a one-second grid are centered at 17:10:38 and 17:29:01. We pick the largest median, take the earliest tie, remove all overlapping windows and repeat. On 90-second windows the two centers move to 17:10:29 and 17:28:47. With 30-second windows an episode near 17:08:31 takes second place. With 156 seconds the leading window centers at 17:09:30 and includes much of the earlier activity. [Scores at the actual call times](motion_targets.csv) are lower than the optimized peaks.
* **Grid choice.** Repeat the one-minute bins with each of 60 possible whole-second start offsets. In [all 60 grids](motion_offsets.csv), the three strongest bins include a center in each of the two previously studied station intervals, 17:09:45–17:12:21 and 17:27:30–17:30:06, end exclusive. The top two cover both intervals in 35 grids. The grids heavily overlap.
* **Clipping.** Discard individual differences involving either digital limit (0 or 1023), keeping frames with at least five of nine changes. The top three clock minutes retain their ranks. Discarding entire frames that touch a limit instead leaves 17:08 and 17:10 below the 90% coverage floor. At 60% coverage under that rule, 17:10 and 17:28 rank first and second. True amplitudes of clipped signals are unknown.
* **Faults.** The [two rejected frames](../probes/readings.csv) just before the return thermometer reading are 17:28:46.374 and 17:28:46.977. The first contains an invalid command word of 512 in addition to the invalid housekeeping word. Removing ten seconds on each side of every rejected frame and requiring 60% coverage leaves the three clock ranks unchanged. The return minute has only 65 frames left.
* **Statistic.** Vertical changes alone give the same three clock minutes in the same order. Horizontal changes alone put 17:10, 17:29 and 17:28 first. Measuring deviations from 511 counts instead of successive changes puts 15:02 and 13:56 first, when station leveling commands are present.

## Replay

From this folder run `uv run --script motion.py --check`. The [decoder](../../../../shield_raw.py) checks the source MD5 and retrieves the tape if needed. Omit `--check` to rewrite the five tables. Times are UTC. The clock table labels bin starts. The rolling tables label centers. Rank bounds on the target table include ties. On sensitivity rows the count of frames touching limits is measured before extra exclusions.
