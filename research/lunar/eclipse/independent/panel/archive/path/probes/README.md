# The thermometer beside the roof level

When the Apollo 15 pilot [asked about the bubble level](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643), the sunshield thermometer beside the roof level had just fallen three counts. The station had [two separate levels](../antenna.md). We cannot tell which one the pilot was reading. He [checked the station again about 18 minutes later](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475430). The same thermometer fell three counts again. Those are the only two drops that large in 1,580 paired intervals on the deployment tape.

**Only the first visit has direct evidence of lost light.** The second strengthens the connection between the visits and the instrument readings. Neither tells us which object got between the Sun and the detector.

![The level, thermometers and solar cells on the roof, with four successive scans at each visit](visits.svg)

[Return to the magnetic and optical timeline](../README.md) · [Read the samples and quality flags](readings.csv) · [Check the eclipse comparison](shield.md)

[Matching the initial readings](matching.md) limits what we can learn from the later tapes. No other tape has the same six starting values. Across 38 selected tapes, the two visits and two known eclipses are the only intervals in which the roof fell at least two counts while the plate rose at least two. The eclipses developed over a different timescale. These comparisons were chosen after inspecting the visits.

## Two locations, one radio link

Grok Open located the flight design in [NASA's Apollo 15 handbook, drawing 3.1](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=25). We checked the drawing and used the page orientation above. The center of the roof carries the bubble level, AT1 and a second sensor AT2 drawn in a cutaway. The [solar cells and their plate thermometer AX2](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=130) sit at a corner. These locations come from the design. Exact positions on the deployed station are unknown.

The [telemetry scan](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=102) puts AT1 just 0.604 second after solar cell 2 and AX2 another 1.812 seconds later. The channels share electronics. The plate count rises as it cools, while the sunshield count falls. At the first check the light fell, the two readings moved in opposite directions and the [pilot described the edge of the bubble](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473654).

* **A simple carryover from the dark cell looks unlikely.** AT1 still read 169 after the cell returned to 33. At the later check it fell to 169 after another normal 33. AT2 stayed at 166, even immediately after cell 3 read zero. Between AT1 and AX2 the two intervening values were 100 and 115 on both visits.
* **A whole-roof cooling model fails.** Five days later the station passed through an eclipse. Scaling [its cooling rate](shield.md) to the earlier light gives only about 0.2 count for ten seconds of full shade. AT1 also recovered far faster than the eclipse model predicts. Local cooling of a small patch and an electronic effect remain possibilities.
* **The second visit has weaker data.** At 17:28:46.374 UTC slot 24 returned 262, outside the eight-bit range. The next frame had a bit-error flag. The [magnetic tape](../continuity.md#a-different-problem-on-the-return) has a missing vector right between those two frame times. The following readings passed the individual checks. Even discarding that entire scan, AX2 rose from 244 at 17:27:55.660 to 246 at 17:29:44.333 and stayed at 246 for one more reading. No such two-count rise occurred across [18,802 comparable intervals](thermal.csv) on twelve later mornings. The [TV record](../sightline.md) leaves room for a brief earlier shadow between samples. We cannot time one from these readings.

The [request to leave the station alone](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475436) belongs to the later visit. It cannot establish that the pilot avoided touching the station at the first one. The [crew debrief, page 10-55](https://www.ibiblio.org/apollo/Documents/Apollo15TechnicalCrewDebriefing.pdf#page=159) describes how easily the station could move.

## Could the recorder or another piece of hardware do this?

A [common change in converter gain and offset](converter.md) cannot fit the four successive readings at either visit if the sensor inputs stayed fixed. Two channels stayed at 100 and 115 while the roof and plate diverged. The test allows a full count of uncertainty per reading. Faster or channel-specific errors remain possible.

Equipment shadows have historical precedent. An [Apollo 11 study](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2385-LunarSurfaceTemp_Apollo%2011%20Data.pdf#page=8) used measured illumination in its thermal model and [marked a hardware shadow](https://www.lpi.usra.edu/lunar/ALSEP/pdf/ALSEP%20%2385-LunarSurfaceTemp_Apollo%2011%20Data.pdf#page=21) on a nickel thermometer trace. The equipment and timescale differ. The [Apollo 15 antenna](../antenna.md) is poorly placed to cause this particular dip.

## A test at the other landing site failed

After seeing the Apollo 15 drops, we [fixed a persistence test](plan.md) for Apollo 14. In each window look for two consecutive counts at least two below the median of each five-minute flank. [All 90 slots](scans.csv) were screened. Slots 24 and 25 lacked enough usable data on the return visit.

| UTC window | AT1 in the window | AT2 in the window | Slots passing |
| --- | --- | --- | --- |
| Apollo 14, Feb 6, 11:59:51–12:03:30 | 158, 157, 157, 157 | 158, 158, 158, 158 | 21, 26, 41, 84 |
| Apollo 15, Aug 1, 17:10:30–17:12:30 | 169, 169 | 166, 166 | 27 only |
| Apollo 15, Aug 1, 17:28:30–17:30:30 | 169, 171 | 166, 166 | 9 only |

Only the first Apollo 15 visit passed for a sunshield sensor. Subtracting AT2 from AT1 gave the same verdict. On Apollo 14 the three solar channels passed along with a receiver channel. [The contemporary station report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=4) says a separate ion gauge registered crew movement at the central station during the moonwalk. [The next report](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=6) dates antenna realignment to 12:01. That supports the crew's presence, while handling the antenna leaves another possible source of shade. The [first valid plate temperature](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=7) came hours later.

## Replay

Run from this directory. The scripts fetch missing [JAXA tapes](https://data.darts.isas.jaxa.jp/pub/apollo/pse/) and verify their checksums. The [paired analysis](thermal_hits.csv) requires consecutive scans 53–56 seconds apart with AT1 preceding AX2 by 1.80–1.83 seconds. Across 18,805 paired intervals in the [same twelve controls](../fresh.csv), none had even a two-count fall in AT1. To omit the suspect scan, compare the outer values of valid AX2 triples spanning 107–111 seconds. This is a retrospective search with overlapping intervals and shared hardware. The counts do not give odds of a human shadow.

```sh
python3.12 -IBS visits.py
python3.12 -IBS thermal.py
python3.12 -IBS drawing.py
uv run --script shield.py --check
git diff --exit-code -- .
```
