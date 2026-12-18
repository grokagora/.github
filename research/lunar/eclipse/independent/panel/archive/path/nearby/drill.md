# Could we hear the drill in the seismic peaks?

**The signal failed to identify powered drilling.** The TV record is more informative. The commander leans on the drill at the magnetometer approach peak. At the strongest horizontal peak he has stepped back. By the return peak, Houston had [ended heat-flow drilling](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1474121) about 14 minutes earlier. The commander [reported aligning the heat-flow experiment](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475412). Other movements by either astronaut remain possible.

| Ten-second center, UTC | What the camera or journal supports | Strongest short-period frequency in 2–23 Hz |
| --- | --- | ---: |
| 17:08:34 | [Commander at the drill](https://apollojournals.org/alsj/a15/a15v.1473326.mpg), about 71 seconds into the clip | 6.1 Hz |
| 17:10:07 | [Commander standing away](README.md), about 164 seconds into that clip | 2.4 Hz |
| 17:29:15 | [Pilot leaving the station](https://apollojournals.org/alsj/a15/a15v.1475315.mpg), about 122 seconds into the clip | 6.6 Hz |

The first center uses the lower coverage threshold in [the horizontal analysis](horizontal.csv). These are selected intervals, distinct from the radio times and from the three full minutes.

The [August 2 operations report](prior.md) places much of the signal observed during drill work above the instrument’s frequency range. That matters for the motor test. Lifting the stuck stem by hand is a separate action.

## Calibration failed

We [chose the intervals and two frequency bands](drill-test.md) before examining spectra. [NASA lists](https://ntrs.nasa.gov/api/citations/20120016363/downloads/20120016363.pdf#page=7) 280 revolutions and 2,270 impacts per minute. Rotation gives 4.67 Hz. Impacts at 37.83 Hz could appear at 15.17 Hz on a 53 Hz grid if the instrument passed that signal. Actual speeds can vary with load.

For each band, compare each likely run with each hands-off interval. At nominal timing the rotation measure was **lower in all nine comparisons**. The impact measure was higher in five of nine. Neither separated them as planned at any [tested time shift](drill_bands.csv). The intervals share the same equipment and each contributes to three comparisons.

We also looked for slow changes in the short-period channel after inspecting its values. Take one-second means, then the median absolute departure from 494.07 counts, the median of those means from 17:00 to 18:05. All three likely heat-flow runs exceeded all three pauses. But the 17:10:07 peak scored 9.80, inside the running range of 9.63 to 32.57, while the commander was away from the drill. Separation also failed with a one-second later start and in [later core drilling](https://apollojournals.org/alsj/a15/a15.sta8.html#1481801).

## Replay

Run `uv run --script drill.py --check` from this folder. [All scores](drill.csv) include three exploratory core intervals covering [short bursts](https://apollojournals.org/alsj/a15/a15v.1481754.mpg), [sustained drilling](https://apollojournals.org/alsj/a15/a15v.1482604.mpg) and [the final push](https://apollojournals.org/alsj/a15/a15v.1482841.mpg). Comparisons cover an auxiliary water adjustment, stem threading and a pause before pulling up the drill. The camera and commentary do not establish continuous motor power. One core interval includes one sample at a digital limit.

Use the [same accepted frames](motion.py), placing each [short-period word](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) at its nominal offset from word 2. Keep the gaps. Subtract the Hann-weighted mean, apply the Hann window and evaluate squared Fourier amplitude every 0.1 Hz. Divide mean power within 0.5 Hz of the target by mean power 0.5–1.5 Hz away. The scores are unsuitable for assigning any peak to a person.
