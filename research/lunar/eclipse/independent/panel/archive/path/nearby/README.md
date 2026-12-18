# Apollo 15’s three strongest seismic minutes

**The pilot announced his approach to the magnetometer, asked about a bubble level and later reported checking the station again. The minutes containing those three calls rank second, first and third in recorded seismic change during the second moonwalk.** Only the first station check also has [two nearly dark solar readings](../README.md).

On the next moonwalk the crew [counted to pull a stuck core](pulls.md). The seismic record rose with the effort even while all three solar channels stayed bright. [Hear the seismometer at 32× speed](core.wav).

The [1971 operators](prior.md) reported signals during drilling. We checked the counted pulls against a [1972 task timeline](stages.md) and [camera movement](pan.md). The strongest seismic interval overlaps a pan.

![Three-axis seismic change across 321 UTC minutes, with a larger view of the three calls](motion.svg)

[Listen to the approach](https://apollojournals.org/alsj/a15/a15v.1473326.mpg) · [Hear the question](https://apollojournals.org/alsj/a15/a15v.1473615.mpg) · [Watch the return](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) · [Read the method and all ranks](motion.md)

The [mission report](https://an.rsl.wustl.edu/apollo/data/a15/station8/pse/docs/pse_psr.pdf#page=5) already documented detection of crew activity. What this comparison adds is the timing against the light, magnetic field and voice records. The seismometer provides a different physical measurement, though the instruments shared a radio link. It strengthens the evidence for activity around the station. It cannot identify a person, a footfall or the object casting a shadow.

## How close was the match?

| Pilot call on August 1, 1971 UTC | Rank among 320 usable minutes | Other evidence |
| --- | ---: | --- |
| [17:08:31, approaching the magnetometer](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473431) | 2 | The magnetic field rose later in that minute. The largest recorded vector came after a gap, at 17:09:28 |
| [17:10:43, asking about the level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643) | 1 | One cell fell from 33 to 1 about two seconds before the question. Another read 0 about seven seconds after it |
| [17:28:30, checking the station again](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475430) | 3 | The camera shows the pilot beside the station. A thermometer fell again. The solar cells stayed bright at their sample times |

The [two visit windows](../../traverse/transfer.md) were fixed for the optical test. All three calls were already part of this investigation. We examined seismic data around them before choosing this statistic. The crew spent much of the moonwalk far from the instrument. A calculation assuming three randomly chosen minutes would overstate the evidence. The two early minutes include clipped signals. Removing individual changes that touch either limit preserves the ranks. [Other measurement choices](motion.md) change the order.

## A second measurement of motion

We then [specified a check](timing.md) using just the horizontal axes from the [XA archive](https://iopscience.iop.org/article/10.3847/PSJ/ac87af). It uses the same lunar transmissions. The two largest ten-second scores fell in the two different visit windows, even before separating nearby peaks.

| Visit | Window | Strongest ten seconds, center | Difference from call | Rank |
| --- | --- | --- | --- | ---: |
| First | 17:09:45–17:12:21 | 17:10:07 | 36 seconds earlier | 1 |
| Return | 17:27:30–17:30:06 | 17:29:15 | 45 seconds later | 2 |

Of 19,251 overlapping ten-second windows, 19,103 had at least 53 usable changes on each axis. We rejected both limits, missing values and pairs outside 0.1–0.2 seconds, using the ATT clock with four samples per frame. We combined the two median absolute changes by geometric mean. The peaks also lead the 4,124 eligible windows centered during [Station 8](../../traverse/rover_freeze.md). At 30 and 60 seconds, the two visits still give the largest two peaks separated by at least a minute, in reverse order. Lowering the minimum to 33 at ten seconds puts the magnetometer approach second and the return third among separated peaks. [Full ranks](horizontal.csv)

**The planned pause check did not work.** The ten seconds centered on each radio call measured 99% and 70% of the geometric mean of the two twenty-second flanks. These were the 4,193rd and 2,169th smallest [ratios](pauses.csv) out of 13,079 usable splits with positive flanks. A 36-second lead and a 45-second lag leave ample room for other causes.

A [different, exploratory test](pause.md) found that short-period vibration eased by 43% and 41% during the full exchanges relative to the quieter adjacent interval. The exchanges lasted 20 and 36 seconds. Giving [all 50 pilot calls](speech.md) a free choice of duration puts the visits fifth and third for the deepest dip. The two best starts both concern the flag. This signal is sensitive to duration and cannot identify who stopped moving.

## What the camera shows

* At the first ten-second peak, the [TV camera](https://apollojournals.org/alsj/a15/a15v.1473326.mpg) shows the commander standing back from the drill with little sideways movement. The pilot is off camera. By the time the solar cells go dark the [commander is working at the drill again](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473636). The strongest ten seconds and the light loss are distinct events.
* At the second peak, [Houston has just warned the pilot to keep clear of the antenna](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475506). The [TV picture](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) shows him moving away from the station. This confirms activity at the second peak. The [view at the solar sample times](../sightline.md) is consistent with the bright readings.

For the first clip, align [four speech turns](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473605) at mission times 147:36:05, :06, :08 and :15 to approximately 161.6, 162.1, 164.8 and 172.1 seconds. Median start time is 17:07:23.3 UTC. Use the [previously measured second start](../sightline.md) of 17:27:13.5. We did not tune offsets against seismic peaks.

As a check on the visible movement, sample at four frames per second over ten seconds and record the median horizontal position of pixels brighter than 120 in the top 80 rows of each 352 × 240 grayscale image. That position spans five pixels in the first shot and 59 in the second. Varying the brightness threshold between 100, 120 and 150 and shifting each interval by up to two seconds gives [4–6 and 43–67 pixels](television.csv). Camera motion, perspective, bright hardware and body rotation all affect this measure. It cannot give a distance or exclude movement by the other astronaut.

[The drill test](drill.md) compared known activities with the signals at the three peaks. Neither the rotation rate nor the possible percussion signal could separate probable drilling from pauses. The TV sequence rules out continuous powered drilling throughout all three peaks. The [magnetic gap](../continuity.md) is also visible while the station continues to send seismic frames.

## A missing gas record

The [gas test](test.md) could not be run. [Frame 002](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15ccig_atmos_density_plots/document_density_plots/a15a_ccig_71_m04674/a15a_ccig_71_m04674_002.tif) covers 15 hours starting at 11:27 UTC on paper. Its lower trace ends around noon, long before either visit. The blank plot supplies no evidence for or against a gas release.

## Replay

From this directory with FFmpeg on the path, run the following. The two archives and video clips are checked against saved digests. The [chart](chart.py) uses the per-minute table.

```sh
uv run --script motion.py --check
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B horizontal.py
uv run --python 3.12 --with numpy==2.5.5 python -B video.py
python3.12 -IBS chart.py
git diff --exit-code -- horizontal.csv pauses.csv television.csv motion.svg
```
