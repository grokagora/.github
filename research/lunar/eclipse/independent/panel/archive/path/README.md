# Four minutes off camera on Apollo 15

**The pilot described where he was going. A magnetometer reacted. Seventy-two seconds after its highest recorded value that day, two solar cells on a different instrument went nearly dark just as he asked about its station’s bubble level.** The timing supports a passing shadow from the pilot or his gear. The instruments cannot identify the object that blocked the light.

![A magnetic surge, then a pair of low solar samples around the pilot’s level question](route.svg)

[Hear the level question about 30 seconds in](https://apollojournals.org/alsj/a15/a15v.1473615.mpg) · [See the readings](../traverse/hadley-detail.csv) · [Compare Apollo 14](../README.md) · [Explore the separate annual signal in 76 lunar nights](night/README.md)

[Verify the central results offline](check.py) with `python3.12 -IBS check.py` from this folder.

## Could the commander have blocked the Sun?

[TV and two site layouts](borehole.md) place the commander at the drill during the first pair of low readings. The drill was six to eight metres north of the station. The Sun was east and slightly south. A shadow cast from the drill would miss the solar cells. The camera does not show the pilot or the cells at that moment.

[TV of the pilot’s second visit](helix.md) shows the upper antenna shift five pixels and move back as his backpack comes alongside. The roof and lower mast stay still. The picture cannot establish contact or identify what blocked the sunlight on the first visit.

## What did another landing site see?

[Apollo 14 sent a normal sunlight reading between the two low Apollo 15 samples](simultaneous.md). The same tracking station in Australia received all three. Five days later, during a known eclipse, those same channels all went nearly dark. The evidence supports a local cause at Apollo 15.

## What happens when engineers switch off the cells?

[Switching off the amplifiers](shade.md) made all three outputs zero. The plate temperature channel stayed flat across 44 readings. During an eclipse the temperature channel moved ten counts toward cold from the same starting value. During the first station visit it also moved ten counts toward cold, from a different starting value. The thermal channel strengthens the case for physical shading. The later check still has no direct light loss.

## The station kept transmitting through the magnetic gap

[The 32-second break](continuity.md) was the day's longest gap between valid magnetic readings. A separate tape contains all 53 expected station frames, including two ordinary solar readings. The other nine gaps longer than three seconds each preserved at most one good frame. The recorded field changed most strongly in the same reconstructed direction on both sides, with opposite signs. This helps rule out a general radio outage. The true field inside the gap remains unknown.

[Four weeks of data](month.md) give 232 gaps longer than three seconds. The approach ranks first by the weaker of the two bordering field strengths. [Flight commands and the timer](flip_clock.md) argue against routine calibration. Other gaps also show intact transmissions and a reversal of the dominant component.

## A third instrument picked up both visits

[The three radio calls in this study fell in the three strongest seismic minutes](nearby/README.md) among 320 usable minutes of the second moonwalk. The station seismometer recorded its largest typical changes during the level question, the approach to the magnetometer and the return to the station, in that order. The strongest ten seconds on the horizontal channels came 36 seconds before the level question. TV shows the pilot leaving the station at the second ten-second peak. The calls were known when we chose the seismic measure. The [powered drill test](nearby/drill.md) failed to distinguish drilling reliably. TV shows the commander standing back at the strongest ten-second peak. He was at the drill again when the cells darkened.

On the next moonwalk the crew [counted together to free a stuck core](nearby/pulls.md). All twelve counting calls scored above the median of the other crew calls for short-period seismic motion. The solar cells stayed bright. [Six counting calls](nearby/free.md) marked ten seconds of stronger shaking than any ten seconds during the next 18 minutes 45 seconds of work. The [previous day’s solo attempts](nearby/solo.md) passed a separate timing check. The [TV record](nearby/sight.md) shows the shaft swinging after the final joint effort. [Matching the shaking on three axes](nearby/match.md) leaves a short-period excess, but a waveform learned on the first day fails to identify the counted pulls.

## Two instruments about 14 metres apart

At 17:08:31 UTC on August 1, 1971, the lunar module pilot told Houston, [“I'm tippy-toeing over to the LSM”](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473431). LSM stood for Lunar Surface Magnetometer. The commander was working with a drill. The [next day's operations report, page 141](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=141) explicitly says the magnetometer recorded the field of a life-support backpack as the crew passed during this moonwalk. It gives no timestamp.

| UTC | Observation | Implication |
| --- | --- | --- |
| 17:08:55 | Field magnitude crosses 25 nanoteslas, then reaches 41.70 | A sharp rise starts before the range change |
| 17:08:56–17:09:28 | 106 consecutive missing vectors | We cannot establish saturation or the true peak |
| 17:09:28.397 | First returning vector measures **50.53 nT**, the largest of 285,823 valid vectors that day | The daily median was 8.83 nT |
| 17:09:33.831 | Station accepts a magnetometer range command | The later reversal is unsafe to interpret as a change of walking direction |
| 17:10:40.846 | Solar cell 2 reads **1**, down from 33 | The first low sample comes 72.45 seconds after the highest recorded field |
| 17:10:43 | [The pilot asks about the bubble level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643) | His next report describes the bubble relative to the mark |
| 17:10:43.262 | The plate thermometer rises from 244 to 247 counts, later reaching 254 | Consistent with cooling |
| 17:10:49.903 | Solar cell 3 reads **0**, down from 44 | The low readings bracket the question |
| 17:11:35–44 | Cells 2 and 3 read 33 and 44 | The light has returned by these samples |

The radio times have about second precision. The other times label samples on separate archived clocks. We fitted no offset. Each cell reports only about once every 54 seconds. Nine seconds between low samples does not measure the duration of a shadow. Cell 1 was bright on either side. We do not know what it read between transmissions.

**The magnetic instrument supports the approach.** It was back near ordinary values during the light dip. The maximum in the minute around the level question was 11.48 nT. The radio record, two physical sensors and an operations report have different evidentiary roles. The two instruments shared the station downlink. The processed version of the same magnetic tape and the bots’ readings of that tape add decoding checks.

Grok Geometry was given the public magnetic tape and the 12:45–18:06 search interval without the target minute. It ranked 17:08:52–17:10:01 first and returned the same three components at 17:09:28. Its disturbance score used a local background. Our [independent replay](field.md) uses the raw vector magnitude. The cause of the gap and the magnetic source remain uncertain.

**A spacecraft supplies an external check.** The strongest complete five-second average at the surface before the range command reached 43.95 nT. In the surrounding four minutes, the [Explorer 35 magnetometer](orbit.md) in lunar orbit reached 8.5 nT in 36 available readings. That was its second highest value of the hour. The two instruments did not see a sustained change of comparable size. A short common disturbance, local field differences or an instrument effect remain possible.

## A second reading on the roof

A [thermometer beside the roof level](probes/README.md) fell three counts at the first visit and again when the pilot returned 18 minutes later. These were its only two such drops among 1,580 intervals paired with the solar plate thermometer. Only the first visit produced dark cell readings. The sunshield recovered too quickly for a simple [eclipse cooling model](probes/shield.md), and the thermometer test failed at Apollo 14. This is evidence of a change at the station during both visits. The cause remains open.

Across [58,869 paired intervals on 38 selected Apollo 15 tapes](probes/matching.md), the roof reading fell at least two counts while the plate reading rose at least two on four occasions. Two were the visits. The other two were during known eclipses. No other tape exactly matches all six starting readings. The thresholds were selected after the visits, so this comparison cannot tell us the odds of a shadow.

## Could the pilot have reached the right side?

The [deployment map, figure 5-52](https://apollojournals.org/alsj/a15/as15psr.pdf#page=119) puts the magnetometer about 14.4 m northwest of the central station. Sunlight came from **east-southeast**, on the other side. Two illustrative routes around the station to a point one metre east of its detector measure about 15.8 and 17.9 m. Covering those distances in 72.45 seconds would take 0.22–0.25 m/s on average. A [NASA motion study, pages 20–21](https://ntrs.nasa.gov/api/citations/19730008096/downloads/19730008096.pdf#page=20) records the pilot walking 15 feet in 12.6 seconds elsewhere, about 0.36 m/s. There was time for a crossing. Neither route is a reconstructed track. The clock gives no exact departure time from the magnetometer.

The [panorama](https://apollojournals.org/alsj/a15/images15.html#11843) followed the dip. The [TV clip of the later visit](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) is more useful as a control. At 17:28:47.6 and 17:28:56.6 the suit and backpack appear to the left of the mast. The line from the inferred detector position toward the Sun projects up and right. The cells returned normal values of 33 and 44. The [frame comparison](sightline.md) is consistent with the pilot standing close without blocking sunlight. An earlier frame is ambiguous. The camera cannot resolve individual cells or show the first encounter.

## Could the station have shaded itself?

The station had [two different levels](antenna.md). The radio exchange alone cannot place a hand beside the thermometer. The antenna points away from the sunlight line at Apollo 15, with a modeled 26 cm of additional separation at the tip. [Two later photographs](panorama.md) show shadows consistent with that direction. They cannot establish where the hardware was during the dip.

Grok Open suggested testing the antenna and the position needed to read the level. The [deployment instructions](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000673234.pdf#page=6) and available pictures do not fix where a person had to stand.

* **Fixed equipment.** Even an irregular fixed silhouette can only gain or lose the area swept by the moving solar disk. In one 54.34-second sampling interval, at most about **1.8 percentage points** of the disk at Apollo 14 or **1.9** at Apollo 15 could change visibility. At Apollo 14 even 163 seconds allows only about 5.4 points. This makes ordinary solar motion a poor explanation for abrupt near-total loss from daylight. These are geometric fractions. We have no calibration equating them to a fraction of the electrical output.
* **A moving antenna.** The [Apollo 14 drawing](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000601201.pdf#page=35), [Apollo 15 drawing](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=130) and [hardware dimensions](https://www.lpi.usra.edu/lunar/ALSEP/pdf/FSFM_RevB_Chg1-red.pdf#page=37) motivate a rough square model. Put the mast 0.68 m east and 0.68 m south of the detector. The sunlight misses its axis sideways by 0.70 m at Apollo 14 and 0.45 m at Apollo 15. With only 0.50 m southward separation and a 5° adverse alignment error, those misses shrink to 0.46 and 0.21 m. The 44 mm mast itself is a poor candidate. The model cannot exclude an extended component, moved assembly, hand or tool.
* **The order on Apollo 14.** The first low at 11:59:51 came about 87 seconds before [Houston specified the new azimuth setting](https://apollojournals.org/alsj/a14/a14.clsout2.html#1345816). The final low at 12:02:34 came a minute after the commander reported the setting. He had already been asked to check alignment. Earlier handling remains possible. The dial adjustment alone does not explain the whole interval.

[Geometry code](geometry.py) uses [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) [minute samples](sun.csv). Divide the angular separation of the two disk centers by the solar diameter to get x. The maximum change in visible fraction is the single uncovered crescent, 2 × (asin(x) + x√(1 − x²)) / π. The estimate uses the local minute rate and constant diameter. For the map, render PDF page 119 with pdftoppm at scale-to 9120, crop x 1870, y 1030, width 1060 and height 735. Station and magnetometer points are about (347, 496) and (174, 111). The 50 m scale spans 244 pixels on a separate rendering at scale-to 1520.

## How often did the signal recur?

We [specified a stricter search](plan.md) after seeing both visits. A cell must read 0 or 1 with a median of at least 15 on each five-minute flank and at least three readings per flank. A second cell must do the same within 60 seconds. Merge nearby matches separated by less than five minutes.

| Data | Eligible readings | Low readings | Low readings in pairs | Episodes |
| --- | ---: | ---: | ---: | ---: |
| [70 previously selected tapes](daylight.csv) | 288,951 | 16 | 9 | 2 |
| [12 more Apollo 14 mornings](repeat.csv) | 55,967 | 0 | 0 | 0 |
| [12 more Apollo 15 mornings](repeat.csv) | 56,393 | 1 | 0 | 0 |

The [two episodes](pairs.csv) are the Apollo 14 and 15 level checks. Two outer Apollo 14 lows lose baseline support under this rule. The original 70 tapes include the discovery examples, different cell orientations and many eclipse dates. Seventeen Apollo 16 files lacked comparable cells. We fixed the [24 additional files and prediction](fresh.md) before retrieving them. All passed the coverage requirement. The single additional zero has a [broken frame sequence](context.csv) of 55, 56, 41, 58 with an error at 56. We retained the zero. No new pair appeared.

The [temperature follow-up](plate.md) was fixed after checking the new solar values, before reading their plate channel. Among [18,849 later intervals](plate.csv) of 53–56 seconds, none rose by more than one count. This includes 1,209 starting at 240–253. On the deployment tape the only [three larger rises](jumps.csv) were +3 and +7 during the first check and +4 during the second. An out-of-range value and a nearby bit error weaken the second result. The thermometer shares the mounting plate and downlink. Temperature limits, selection and dependence between samples preclude estimating a chance probability.

## Other leads and reproduction

[The 76 lunar nights](night/README.md) show a separate repeating signal. [The deep moonquake test](nests/README.md) finds no consistent evidence for one group triggering another. [Three lunar liftoffs](departure.md) give a magnetic positive control and mixed solar changes. [Reproduction commands](replay.md) cover each source. We have not established priority for any of the candidate findings.
