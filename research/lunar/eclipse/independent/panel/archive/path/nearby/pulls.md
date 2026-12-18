# The Moon recorded a struggle with a stuck drill core

On August 2, 1971, the Apollo 15 astronauts counted to three as they pulled together. **All 12 counting calls in the mission transcript had more seismic motion in the next ten seconds than the median of the other 71 crew calls.** The solar cells at the central station stayed bright throughout the extraction.

[Compare each count with the strongest ten seconds of later work](free.md). Six of the twelve exceed that maximum. Two of those six windows overlap.

When [three long-period channels moved about as much](match.md), the counted pulls still tended to produce larger short-period changes. A [comparison with filmed movement](boots.md) and a failed cross-day waveform test leave the source unresolved. The playback includes the crew, the ground and the instrument response.

The [1971 operations team already recorded signals during drill work](prior.md). We found no earlier account matching individual counted pulls to the tape. A [1972 task timeline](stages.md) lets us compare recovery with taking the core apart. A [camera check](pan.md) finds two high-scoring counts without a visible pan. The strongest count overlaps a pan.

![Ten minutes of seismic change with counting calls and other crew speech marked at their original timestamps](core.svg)

[Play ten minutes of the seismometer in 18.75 seconds](core.wav) · [See the technical transcript times](voice.csv) · [Check the radio and TV evidence](voice.md)

The [09:47:44 UTC call](https://apollojournals.org/alsj/a15/AS15_TEC.PDF#page=998) includes two counts. On our original measure that ten-second window ranked first among 1,251 overlapping windows starting at whole seconds from 09:38:00 to 09:58:50. It begins **8.875 seconds into playback**. Excluding frames that touch a digital limit moves it to fifth. The new leader starts at 09:49:48, a second before another count. [All 12 remain above the other calls’ median](limits.csv).

## What can be checked independently?

* **Another day.** The commander [tried to lift the same core alone](solo.md) on August 1. Both efforts passed a separate timing test. The horizontal motion failed to identify a repeatable direction across days.
* **Another measurement.** The [rover camera shows the shaft swinging](sight.md) after the final joint lift. Earlier in the clip one astronaut changes posture while the stem remains nearly stationary. At the three clock offsets suggested by the radio, five-second seismic readings during the joint lift are 2.57–2.78 times those during the earlier lean. The film cannot verify the strongest seismic window.
* **The crew's exertion.** The [mission report’s heart-rate plots](https://an.rsl.wustl.edu/apollo/data/A15/resources/A15_MissionReport.pdf#page=153) cover the work from mission time 164:09:36 to 164:17:57. The commander's trace rises toward 100 beats per minute. The pilot’s is near 120–125 around the end of the extraction, with similar levels earlier. These are approximate readings of Figure 10-5 on PDF pages 153–154. At about a minute per original image column, the charts cannot test the ten-second windows. The [journal commentary](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641757) already discusses them.

NASA’s [sample compendium](https://www.nasa.gov/wp-content/uploads/static/history/alsj/a15/A15DeepCoreDrill15001-006Lunar%20SampleCompendium.pdf#page=1) documents the 242 cm core, samples 15001–15006. The [mission report](https://apollojournals.org/alsj/a15/a15mr-14.htm) describes the difficult removal and plans for a mechanical jack. The struggle and recovery are historical facts. The comparison here connects that work with a specific pattern on the seismic tape.

## The last pull is on camera

The rover camera missed the strongest episode. A [later TV clip around 50 seconds](https://apollojournals.org/alsj/a15/a15v.1641702.mpg) shows the crew rising together as the core came loose. The [final counting call](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641752) starts at 09:51:52 UTC. The reply five seconds later describes nearly taking off with the core.

| Short-period channel, August 2 UTC | Median change in digital counts |
| --- | ---: |
| 09:51:44–49 | 67.50 |
| 09:51:49–54 | 35.83 |
| 09:51:54–59 | **106.88** |
| 09:51:59–09:52:04 | 98.46 |

The median in the [instrument trace](release.csv) nearly triples across the middle two intervals. Removing frames that touch a digital limit leaves 35.83 and 106.12 counts in those intervals. The final count is at 16.625 seconds in the sped-up recording. In the movie the [bright patch near the crew’s hands](rise.csv) moves up about 26–38 pixels from 50.1 to 50.9 seconds. A separate foreground feature changes by at most half a pixel. We selected both regions after seeing the clip. This measures a shift in brightness, without tracking an individual hand.

The gate exchange around 25 and 27 seconds corresponds to [09:51:30 and :32](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641730). The request for help near 42 seconds and the reply after release near 52 seconds correspond to :45 and :57. They put the rise around :54–56, with several seconds of uncertainty. The film and the instrument agree on the episode. We cannot assign a seismic sample to the moment the core came free.

## How much depends on the transcript?

The [mission transcript comparison](voice.md) uses 83 crew speech starts. The median short-period score was 91.06 during counts and 55.48 otherwise. The shorter edited journal combines some turns. We started with that version and then repeated the comparison on the mission transcript. Both describe the same conversation.

[Journal times](pulls.csv) · [Sensitivity checks](pulls_ranks.csv) · [Original station comparison](pulls-test.md)

From the [first joint pull](https://apollojournals.org/alsj/a15/a15.coreextract.html#1640936) at 09:43:36 through the [final release](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641752) just before 09:51:57, the journal has 74 distinct crew speech starts. Twelve include a count beginning with “1, 2”. Several lines contain multiple attempts. The timestamps mark speech starts, so we cannot assign individual shocks to a spoken number.

| Ten seconds from each speech start | 12 counting | 62 other | Fraction of comparisons higher during counts |
| --- | ---: | ---: | ---: |
| Short-period vertical | 91.06 | 55.09 | 86% |
| Long-period, three axes | 8.00 | 6.92 | 72% |

All twelve short-period scores exceed the other calls' median. At [10:05:27](https://apollojournals.org/alsj/a15/a15.coreextract.html#1643127) the commander counted how many sections remained. That single comparison scored 34.72.

We examined the first and final attempts and saw two strong short-period episodes before searching the transcript for all the counts. Moving all 74 starts together through the 501 seconds of the extraction, only two seconds earlier ranked higher on the short-period comparison. Even omitting 09:47:44 and 09:49:49, the counts win 83% of the comparisons. Keeping the earliest start and skipping overlapping ten-second windows leaves five counting starts and 25 others, with 90% wins. The five-second test ranks first on both instruments. At fifteen seconds the short-period comparison ranks eleventh. On the technical transcript, only eight of twelve counts exceed the average of their two immediate ten-second neighbors. Part of the contrast reflects activity that lasted beyond the call.

These retrospective ranks describe an association. The speech and time windows overlap. The equipment and both astronauts moved together. The test shows the seismometer could register activity around the core site. It cannot say which movements caused the peaks at the [previous day's station checks](README.md).

## Why the first moonwalk cannot confirm a shadow

On July 31 the crew [photographed the station](https://apollojournals.org/alsj/a15/a15.alsepdep.html#1253538) and deployed a sunshield at the magnetometer. The three solar channels returned zeros in the entire station window and both five-minute flanks. There was no illuminated baseline. The [detector power command](../probes/converter.md) arrived at 19:32:03.763. The first nonzero solar reading followed 7.245 seconds later. The [first complete magnetic record](pulls_startup.csv) starts at 19:32:10.405, over 21 minutes after sunshield deployment. The short partial record at the beginning of that file cannot cover the missing interval.

On August 2, the core extraction away from the station provides a useful contrast. [Cell counts](pulls_solar.csv) stayed at 59–60, 41 and 54. The 156 seconds centered at 09:51:55 contain three readings per cell and no qualifying dip. None of the frames in either solar comparison or its flanks reported a command or quality rejection.

## Replay

Use Python 3.12, NumPy 2.5.5 and FFmpeg on the path. The earlier station test led to the core comparison. We chose the counting analysis after seeing the record.

```sh
uv run --script pulls_check.py --check
uv run --script voice.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B release.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B listen.py --check
python3.12 -BS core_plot.py
```

[Playback](listen.py) uses the [JAXA seismic tape](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.2) alone. There is no microphone audio in the WAV. Place [short-period words](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) at nominal offsets in each frame, linearly interpolate to 250 samples per second, subtract the mean, use one gain and fade the endpoints over 10 ms of playback. Play at 8 kHz for a 32× speedup. The waveform spans 09:43–09:53. The [plotted scores](core.csv) use the original consecutive differences without interpolation. Eighteen samples touch a digital limit in the ten-minute frame selection.

The [movie check](release.py) samples ten grayscale frames per second at 352 × 240 pixels. Use the median row of pixels above 150, 173 or 195 in columns 106–169, rows 15–87, and compare with columns 218–252, rows 129–159. The origin is at top left. The same script drops seismic frames with any short-period word at 0 or 1023 for the clipping check.

The [decoder](pulls_check.py) checks the transcript and tape digests. It uses [short-period](pause.md) and [long-period](motion.md) median frame scores in telemetry counts, with 80% minimum coverage. When two crew lines start together, use counting if either counts. Compare all pairs of counting and other starts, giving half credit for ties. Rotate start times by whole seconds with wraparound and score each at its new position. Windows may extend past the last call. The last row of the time table is a separate comparison. Solar slots 84, 26 and 41 correspond to cells 1, 2 and 3. Times are UTC.
