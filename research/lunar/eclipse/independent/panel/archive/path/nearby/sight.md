# When the drill stem moves

The Apollo 15 rover TV shows one clear two-person lift during the August 2 extraction. The images distinguish an astronaut changing posture from the drill stem moving. They give no independent view of the [strongest seismic interval](pulls.md) or an exact instant when the tip cleared the soil.

![Two actions on rover TV and the seismic response for each possible clock offset tested](posture.svg)

## One astronaut leans back, then two lift

In the [last movie](https://apollojournals.org/alsj/a15/a15v.1641702.mpg), the camera finds one astronaut holding the stem. From 35.5 to 36.5 seconds the backpack patch drops 15 pixels. A patch around a fitting on the stem stays level relative to the terrain. Across the whole 28.0–38.9 second shot, the fitting stays within one pixel vertically and the stem center at image row 123 stays between columns 219 and 221 after correcting for camera motion. Even the six-pixel picture jump at 32.7 seconds also moves the rover fender and terrain.

The next pan complicates a second posture change around 40–42 seconds. Another astronaut comes into view around 44–45 seconds. The crew [rise together](rise.csv) around 50.6 seconds. Their bodies partly hide the shaft during the rise. When it becomes clear, the shaft swings right and back left while the terrain and fender hold steady.

| Seconds into movie | Shaft column | Horizontal shift per 40 rows down | Terrain shift in x | Fender shift in x |
| ---: | ---: | ---: | ---: | ---: |
| 51.0 | 135 | 1 | 0 | 1 |
| 52.2 | 149 | 6 | 0 | 0 |
| 54.9 | 129 | 11 | −1 | 0 |

All values are pixels. The two shots use separate reference frames. These are projected positions of a line crossing a fixed row. They do not measure axial travel, force or total length. The [radio exchange](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641730) puts the crew rise near 09:51:54–56 UTC with several seconds of uncertainty. We did not use the seismometer to set that clock.

## Did the two actions sound different to the seismometer?

We compared five seconds beginning in movie seconds 35 and 50. The [radio exchanges](pulls.md#the-last-pull-is-on-camera) place the start of the movie roughly three to five seconds after 09:51:00 UTC. We applied the same clock adjustment to both events. The table shows median short-period seismic change in digital counts.

| Time added to movie | Lean | Joint lift | Lift divided by lean |
|---:|---:|---:|---:|
| 3 s | 38.97 | 100.26 | 2.57 |
| 4 s | 38.38 | 106.88 | 2.78 |
| 5 s | 38.56 | 106.88 | 2.77 |

**The joint lift scores higher with every whole-second offset from one to seven seconds.** This ordering survives dropping frames at digital limits, doubling the windows to ten seconds or using the long-period instrument. [All offsets and measures](posture.csv)

The comparison was chosen after we knew about the large reading during the final lift. The windows overlap across offsets, so this is one comparison. Two people moving, changes in footing, a moving shaft and other activity all coincide in the later interval. The test links the seismic rise to visible work without isolating the source.

## What the camera saw earlier

* [1640943](https://apollojournals.org/alsj/a15/a15v.1640943.mpg) shows rover hardware and a pan over the ground. [1641251](https://apollojournals.org/alsj/a15/a15v.1641251.mpg) shows tracks, a wheel and rover hardware during the strongest counted effort. We could see no lift in either.
* Later in 1641251, a shadow crosses the bootprints. The right patch darkens from 121 to 21 gray levels between 98 and 99 seconds. The left stays above 110 until 99.2, then reaches 22 by 99.4. Nearby ground stays above 100. The [wrench exchange](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641423) at 164:14:23 and :26 is audible near 92 and 95 seconds. The journal already identifies this shadow with the pilot's trip.
* In [1641519](https://apollojournals.org/alsj/a15/a15v.1641519.mpg), a second shadow crosses the tracks. At 88.3 seconds the right patch is at 24 and the left at 121. By 88.7 both are below 25 while the adjacent tread stays above 135. A suit fills the frame and the camera tips skyward. The [TV discussion](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641638) at 164:16:38 and :55 falls near 80 and 97 seconds. Neither shadow identifies a person by shape alone. These are rover views on August 2, separate from the August 1 solar-cell data.
* The [QuickTime version](https://apollojournals.org/alsj/a15/a15v_1641723.mov) shows the same pan and lone astronaut. The journal describes the [16 mm camera coming off its rover post](https://apollojournals.org/alsj/a15/a15.coreextract.html#1643644) for a later drive and a [full indicator](https://apollojournals.org/alsj/a15/a15.coreextract.html#1644427) after attempted filming. We located no second camera view of a pull.

## Replay

We already knew the radio times. We screened two-second contact sheets, selected regions by eye, then measured images without any audio or seismic inputs. The screen could miss brief actions. Clips start at different offsets from their nominal labels. A 0.1-second sample grid refers to video playback only.

[Pixel tracks](stem.csv) use normalized cross-correlation with the 34.8 and 52.0 second frames. We searched for a dark straight shaft across 82 rows, maximizing the median difference between the line and the darker of its two flanks five pixels away. Support is the fraction of rows with both flanks brighter by more than six gray levels. It stays below 65% at 50.0–50.9 seconds and reaches 78–100% at 51.0–54.9. Moving the search band up or down two rows changes the reported center by at most one pixel in the 28.0–38.9 and 51.0–54.9 intervals.

[Shadow measurements](silhouettes.csv) track the ground against frames at 98 and 88 seconds respectively. Patches show medians and fractions below 55 on a 0–255 scale. Blank entries mean a match below 0.70 or incomplete coverage. FFmpeg may flag damaged frames at the ends of the movies near 155.2 and 106.2 seconds, outside both tests.

With FFmpeg and curl installed, run `uv run --script sight.py --check`. Add `--sheets` to recreate all five contact sheets in the local cache.

Run the [seismic replay](pulls.md#replay) including [release.py](release.py) to verify the two sets of windows. Use `python3.12 -IBS posture_plot.py` to redraw the [chart](posture_plot.py). Each position series begins at zero after correcting for terrain motion. The chart rounds the five-second values to whole counts.
