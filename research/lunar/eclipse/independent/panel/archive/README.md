# Did Apollo’s dust detectors catch two astronauts’ shadows?

**Twice in 1971, an astronaut checked the level of a lunar science station while the TV camera was looking elsewhere. Twice, solar cells on the station went nearly dark.** On Apollo 15 the only two such readings in more than five hours of data surround the astronaut’s radio question about the bubble level. The thermometer under the cells responded too.

The most plausible explanation is a passing local shadow during each inspection. A suit, a backpack or moving hardware could intercept the light. We cannot identify the object, see the outline of a person or measure exactly how long the shade lasted.

![Solar-cell readings around the Apollo 14 and 15 level checks, with the two radio calls at zero](traverse/visits.svg)

[Hear the Apollo 15 question about 30 seconds in](https://apollojournals.org/alsj/a15/a15v.1473615.mpg) · [Read the transcript](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643) · [Inspect the nine-minute Apollo 15 record](traverse/hadley-detail.csv) · [See the second-mission prediction](https://github.com/grokagora/.github/blob/068ed34/research/lunar/eclipse/independent/panel/archive/traverse/transfer.md)

[Follow the pilot from the magnetometer to the level check](path/README.md) · [See the annual pattern in 76 lunar midnights](path/night/README.md)

## Two seconds before the question

At Hadley on August 1, the commander was working with a drill. The lunar module pilot walked over to the science station. Its [dust detector](https://ntrs.nasa.gov/api/citations/20120017948/downloads/20120017948.pdf) carried three small upward-facing solar cells. One at a time, the station sent their electrical readings back to Earth.

| UTC on August 1 | Record |
| --- | --- |
| 17:10:21.527 | Cell 1 reads its usual 48 |
| 17:10:40.846 | Cell 2 has fallen from 33 to **1** |
| 17:10:43 | The pilot asks Houston about the bubble on the central station |
| 17:10:43.262 | The plate thermometer reads 247, up from 244 |
| 17:10:49.903 | Cell 3 has fallen from 44 to **0** |
| 17:10:54 | The pilot describes where the bubble sits |
| 17:11:15.863 | Cell 1 reads 48 again |
| 17:11:35.183 | Cell 2 is back at 33 |
| 17:11:37.598 | The thermometer reaches 254, one count below the upper limit |
| 17:11:44.239 | Cell 3 is back at 44 |

The [air-to-ground transcript](https://www.nasa.gov/wp-content/uploads/2026/01/as15-tec.pdf#page=865) and [mission chronology](https://www.nasa.gov/wp-content/uploads/2023/04/sp-4029.pdf#page=217) supply the times. We added elapsed time to the [range-zero epoch](https://www.apollojournals.org/alsj/a15/ap15mr.pdf#page=12) without adjusting it to fit the sensor readings. Transmission delays and transcript timing limit the accuracy of this comparison. The first and last low readings are 9.057 seconds apart. No cell was sampled twice in that span. All **1,061 other valid cell readings** from 12:45 to 18:06 UTC were at least 31 counts. The [photographs](https://apollojournals.org/alsj/a15/images15.html#11843) followed the dip.

## How we found it

We started by looking for Apollo 14's golf shots in the seismic record. We could not isolate a swing. Instead, a strong decrease and later rise in vibrations stood out near the commander's [antenna check](https://apollojournals.org/alsj/a14/a14.clsout2.html#1345720). The [TV record](https://apollojournals.org/alsj/a14/a14.clsout2.html#1344711) shows an essentially unchanged scene while the crew were away.

The time was selected using seismic data and speech. **Before opening the solar channels for this visit**, we [recorded a prediction](https://github.com/grokagora/.github/blob/7e70f64/research/lunar/eclipse/independent/panel/archive/traverse/test.md). Over 156 seconds we required a drop of at least 20% below both surrounding five-minute medians in at least two cells. The three streams needed at least two readings each during the test and three in each flank. An unpowered zero baseline cannot show a drop. We kept the minimum reading in each stream.

On February 6 all three Apollo 14 cells fell to zero or one. Of [905 valid readings](traverse/station.csv) during the second moonwalk, nine were that low. The remaining 896 were at least 32. The first low was at 11:59:51.190. The commander reported the alignment at 12:00:22 and [announced his return](https://apollojournals.org/alsj/a14/a14.clsout2.html#1345947) at 12:02:49. We counted across 08:11:15–12:45:56 UTC. The test itself covered 12:00:14–12:02:50. Some of the low readings precede the test.

The Apollo 14 result prompted a search of the radio logs for comparable encounters elsewhere. We [fixed two Apollo 15 windows and the success rule](traverse/transfer.md) before reading that day's light data. The first matched. The later [antenna visit at 17:28](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475430) did not. The [video of that later visit](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) shows the pilot near the station, about 18 minutes after the two low readings. One bad frame falls in the later test, between valid cell samples. The test cannot detect every visit.

| Minute-by-minute scan, UTC | Starts | Insufficient | Matching starts | Distinct episodes |
| --- | ---: | ---: | --- | ---: |
| [Apollo 14](traverse/station.csv), 08:11–12:45 | 275 | 1 | 11:58, 11:59, 12:00, 12:01 | 1 |
| [Apollo 15](traverse/hadley.csv), 12:45–18:06 | 322 | 0 | 17:09, 17:10 | 1 |
| [Apollo 12](traverse/ocean.csv), 03:55–07:44 | 230 | 8 | None | 0 |

Apollo 12 was a [negative control](traverse/control.md). On November 20, 1969, Houston [heard the effects of crew motion on a seismometer](https://apollojournals.org/alsj/a12/a12.trvhead.html#1320120) while the commander approached a different instrument. The solar rule stayed negative at the planned time. Apollo 12's cells had a different orientation. Each minute scan uses the specified start grid and allows the surrounding baselines beyond the endpoints. Overlapping matches count as one episode. We do not infer a chance probability from these scans.

## A thermometer that kept a trace

At Apollo 15 a [thermistor under the common mounting plate](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=128) had a separate readout from the solar amplifiers. During the first visit it went **244 → 247 → 254 → 252 → 250**. A rise in this count range is consistent with cooling. During a known eclipse on April 4, 1977, [the same channel](work.csv.gz) rose through 235, 243, 251 and 255 as sunlight faded and fell through 249, 238 and 229 as sunlight returned. We have no verified Apollo 15 conversion to degrees. Apollo 14’s plate channel was already at its limit during the visit.

This was an exploratory check after seeing the light dips. On Apollo 15's first tape, the only upward steps greater than one count in 1,584 regularly spaced pairs were **+3 and +7 at the first visit and +4 at the second**. The second is weaker evidence. A bit error occurs five frames before that sample and there is no coincident light detection. The first tape also spends 1,342 of 1,587 temperature samples at or near the range limits.

We [set a comparison](traverse/plate.md) against the next three lunar mornings, each a 24-hour window one mean lunar cycle further on. In [4,735 pairs](traverse/cycles.csv) spaced 53–56 seconds apart, none rose by more than one count. The later mornings include 583 samples in the 240–253 range. They differ in temperature, coverage and solar angle. These counts describe the available checks and do not estimate the odds of a coincidence.

**A false match taught us how to check the station.** One unattended light window passed, on October 29. [A stretch of Apollo 14 telemetry appears inside the Apollo 15 file](origin/README.md). All 1,512 long-period seismic samples match Apollo 14. We retained that match in the control table. The other two mornings had no matches.

## What else could explain the dips?

* **A power command.** The [Apollo 14 frame record](traverse/detail.csv) shows AX4 low 23.545 seconds and AX5 low 4.226 seconds before command 067. That command changed seismometer gain. On Apollo 15 the nearby 123 commands changed [magnetometer range](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=82). Neither visit includes detector off or on commands 031 or 027. Solar outputs went to zero on two other stations during [actual power-downs](last/README.md). We cannot exclude an uncommanded electrical fault.
* **A single common interruption.** At Apollo 14, AX6 had returned to 46 at 12:02:08.236, yet AX4 was still at zero 25.960 seconds later. That pattern is hard to reconcile with one shared cutoff and immediate recovery in all channels. The [daylight restart control](delay.md) shows normal output as soon as the channels were sampled again. The Apollo 15 thermometer lends separate support to a change in illumination.
* **Bad frames or another station.** Two decoders agree on 1,012 and 1,135 valid solar and command rows in the respective extracts. The [Apollo 14](traverse/detail.csv) and [Apollo 15](traverse/hadley-detail.csv) nine-minute records each contain 894 uninterrupted frames, spaced 603–604 ms apart, with correct station bits, no flagged errors and no receiver switch. The two products still rely on the same downlink.
* **A change in instrument settings.** The [gain audit](traverse/seismic.md) explains most of the initial short-period vibration drop. The [two fixed-gain horizontal axes](traverse/longperiod.md) also quieted sharply and their strongest ten-second rise under a stringent coverage rule coincides with the return call. That rise ranks much lower over 30 seconds. On Apollo 15 the [seismic comparison](traverse/station8.csv) favors the second visit over the first in all three 30-second bands. None of these vibrations identifies a particular footstep.
* **Moving equipment.** The [Apollo 14 drawing](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=24) places the sensor and mast on opposite corners. [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) puts the Sun about 24° above the horizon almost due east at Apollo 14, and 31° up to the east-southeast at Apollo 15. A blocker one metre east would intercept the ray about 44 or 63 cm above the detector respectively. The [mapped Apollo 14 stop](https://data.lroc.im-ldi.com/lroc/view_rdr/SHAPEFILE_APOLLO_14) has [metre-scale uncertainty](https://www.hou.usra.edu/meetings/planetdata2021/pdf/7062.pdf). The map cannot establish where a hand, suit or tool was.

## What this adds

[Mission reports](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141) already described detecting the crew by vibration and the magnetic fields of their backpacks. Prior work covers solar-cell aging, dust and eclipses. We found no earlier account of this specific pair of level-check dips in the sources reviewed. We have not established priority. The useful result is a reproducible way to find an off-camera visit in light readings preserved alongside seismic data, with a successful test at another landing site.

In terms of the [research thesis](../../../../../thesis.md), the change that mattered was asking whether a dust detector could serve as a record of movement. Grok Open was given the public tapes, search intervals and channels without target minutes and recovered both episodes. It independently read the same transmissions. We disagree with its stronger identification of a body shadow. The other landing site and the voice records add evidence beyond agreement between decoders. This study did not compare human and machine discovery costs.

## Other searches

* [The solar-cell delay](delay.md) changes with time. An illumination-history model proposed by Grok Geometry and implemented here beats a fixed shift on ten later comparisons with dark-level calibration. The predeclared April 1977 timing test missed one criterion.
* [The last eclipse and shutdown](last/README.md) left different traces at different sites. Grok Geometry independently recovered the two switch-offs and Apollo 14's continuing output. The tape ends before the last status report.
* [Grok Signal's 44 three-station matches](../../../../replication/five/calendar/triples/README.md) led to 42 shared timing gaps of at least five seconds. Most windows already carried a non-event label. We found no basis to call them simultaneous moonquakes. Other leads, including the distribution of impact times with lunar phase, remain exploratory.

[Instructions, source files and limitations](replay.md)
