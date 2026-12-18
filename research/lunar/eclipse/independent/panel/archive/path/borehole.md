# Could the commander have cast this shadow?

**The commander was at the drill, on the wrong side of the station.** The TV camera shows him there during both low readings. The drill was several metres north of the cells. To block sunlight, an object had to be east and slightly south of them. Even a very tall object at the drill misses.

The camera never shows the obstruction. The geometry leaves the pilot, a tool or displaced hardware near the station as candidates. A local instrument fault remains possible.

![Two estimates of the drill location north of the detector and the line toward the Sun running east-southeast](borehole.svg)

## The person we can see

[Watch the continuous shot](https://apollojournals.org/alsj/a15/a15v.1473615.mpg) from 22 to 43 seconds. The commander is working on the stuck drill as the off-camera pilot [asks about the level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643).

| Ground receipt on August 1, 1971 | Approximate clip time | Solar cell |
|---|---|---|
| 17:10:40.846 UTC | 27.4 s | AX5 drops from 33 to 1 |
| 17:10:49.903 UTC | 36.5 s | AX6 drops from 44 to 0 |

[Seven speech cues](borehole_clock.csv) place the start of the movie at 17:10:13.4 UTC by median, with individual estimates from 12.1 to 13.9 seconds past the minute. Moving the alignment five seconds either way leaves both observations inside that shot.

The [84 image samples](borehole_tv.csv) at four per second track bright pixels on the suit and two landmarks. The median column of the bright pixels on the drill stays within 99–103 and a fixed patch on the ground within 187–188. The suit changes posture throughout. These checks help identify the shot and its continuity. The [surface journal](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473636) identifies the worker and equipment. Pixel positions alone give no distance to the solar cells.

## A test independent of height

The [mission report, §4.6](https://apollojournals.org/alsj/a15/ap15mr.pdf#page=31) identifies the second hole as the one drilled during this moonwalk. It places the electronics box about 9 m north-northeast of the station and this hole about 4.5 m west of the box. [The final layout, figure 1-4](https://www.lpi.usra.edu/lunar/ALSEP/pdf/NASA%20RP-1036.pdf#page=15) also puts the western drill site north of the station.

The [Sun](sun.csv) was at azimuth 107.01° clockwise from north. Even its northern edge was at about 106.70°. Every ray from the cells toward the Sun therefore heads south as it goes east. **A body part has to get at least as far south as the cells to intercept any of those rays.**

| [Layout](borehole.csv) | Hole north of station | Minimum southward reach from hole if cells are up to 1 m north of station center |
|---|---:|---:|
| Mission report, treating north-northeast as 22.5° | 8.32 m | 7.32 m |
| Alternate reading of the preliminary map | 6.22 m | 5.22 m |
| Deliberately adverse layout | 3.95 m | 2.95 m |

For the alternate layout, take the HFE marker in [figure 5-52](https://apollojournals.org/alsj/a15/as15psr.pdf#page=119) as the electronics box, then go 4.5 m west. The marker may represent the whole experiment. Use the [same crop and scale](README.md) with the marker at (531, 314) and station at (347, 496). For the stress test, place the box only 8 m away at 45°, then move 5 m at 20° south of west. The stress test and the 1 m allowance for the roof are illustrative. No survey uncertainty is available for this calculation.

The horizontal distance from the hole to the ray through the center of the Sun is about **8.0 m** in the report layout and **6.2 m** with the map. This calculation places the detector 34 cm west and 34 cm north of station center as in [the antenna model](antenna.md). It projects onto a ray beginning at the detector, so any projection behind it is clipped to zero. The simpler northward bound above does not require the exact detector position.

## Replay

Run `python3.12 -IBS borehole.py --check` here with FFmpeg on the path. Pass `--movie FILE` for a local copy. Omit `--check` to rebuild the three tables. Run `python3.12 -IBS borehole_plot.py` to redraw the [diagram](borehole_plot.py). The [script](borehole.py) verifies the movie hash and uses the [solar observations](../traverse/hadley-detail.csv). Exact pixel counts can depend on the FFmpeg version, tested with 8.1.1.

Use the [journal](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473615) at mission minute 147:36. For each identified turn, find the first 0.1 s bin above 2,500 RMS in the selected one-second search interval of the 8 kHz mono track. Some onsets include a tone. The frame measurements use 352 × 240 grayscale video. Count values above 150 in the top 86 rows, above 100 in columns 91–114 and rows 119–135 on the drill, and above 150 in columns 171–202 and rows 157–174 on the ground. Patches were chosen after viewing the clip. Interpolate the [minute ephemeris](geometry.py) to each low sample. For angular radius r and elevation e, subtract asin(sin r / cos e) from the central azimuth to get the northern edge.
