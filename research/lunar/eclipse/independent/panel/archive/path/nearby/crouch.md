# A deep crouch beside the same core

Two minutes and 34 seconds before the [first solo pull](solo.md), the commander bent low and sprang up with the loose drill. **The stem stayed nearly still on screen. The short-period seismic score was about half the score during either pull.** This is evidence against an equally strong signal every time the commander rose at this site. It cannot tell us what happened when he braced his boots and pulled against resistance.

[Watch seconds 71–74 of the rover TV clip](https://apollojournals.org/alsj/a15/a15v.1482604.mpg). The [journal](https://apollojournals.org/alsj/a15/a15.sta8.html#1482701) and its [guide to kneeling](https://apollojournals.org/alsj/WOTM/WOTM-GrabKneelFallRise.html) identify a grab for the loop on the drill. In the image the top of the bright suit region moves from row 12 to 56 and back to 17 at 71.6, 72.6 and 74.0 seconds. A small patch around the top of the upright stem stays within one pixel of its location relative to the terrain in both axes from 71.6 to 74.0 seconds. This test cannot exclude tiny movement or force on a stationary object.

The commander lifted a loose load. The pilot also reported work on the trench at this time. The ten-second interval extends beyond the crouch and can include handling the stem. We found no clear view in the scenes reviewed of an empty-handed rise with comparable foot loading. Two other kneels used the drill for support at [147:36:15](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473615) and [147:41:21](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1474121).

## What the station recorded

All times are August 1, 1971 UTC. Scores are medians of frame-level root mean square changes in instrument counts over ten seconds centered at the indicated time. The short-period channel is SP. X, Y and Z are the three long-period channels. Compare readings within a column.

| TV scene | Center UTC | SP | X | Y | Z |
|---|---|---:|---:|---:|---:|
| Hop back from heat-flow drill | 17:07:26 | 40.69 | 82.46 | 45.88 | 76.08 |
| Standing after hop | 17:07:41 | 42.27 | 13.72 | 9.15 | 7.55 |
| Turn away from heat-flow drill | 17:14:50 | 48.74 | 15.01 | 12.42 | 12.34 |
| Standing after turn | 17:14:58 | 26.23 | 8.66 | 5.94 | 4.24 |
| Pilot steps back from central station | 17:29:16 | — | — | — | — |
| Pick up loose drill | 18:01:15 | 38.30 | 2.27 | 4.17 | 6.47 |
| First solo pull | 18:03:49 | 77.47 | 5.44 | 12.01 | 4.55 |
| Second solo pull | 18:04:07 | 85.24 | 6.47 | 11.67 | 7.50 |

None of the six comparisons matched either pull within a factor of 1.25 on [all three long-period axes](match.md). The pickup stayed below both pulls when scoring five or ten seconds and moving centers by −3, 0 or +3 seconds. Its highest SP median across these choices was 44.20. The lowest for either pull was 62.50. These overlapping windows describe one event.

The pilot’s step back illustrates the danger of attributing a strong reading to a particular action. Six of 17 frames hit a digital limit on a long-period channel. Using SP alone gives 51.18, with a single frame reaching 119.37, above the first pull’s maximum of 109.70. Moving the ten-second window three seconds later gives 76.92 with the original four-channel rule, above the correspondingly shifted first pull at 71.21. The pilot was at a different location. Neither the camera nor the sensor isolates one astronaut.

## How to check the timing

We selected the six scene centers from images and radio before extracting these scores. The broader tape and solo results were already familiar. The movie filenames give only approximate starts. The opening tones immediately before these ground transmissions provide local checks.

| Clip and action in seconds | Tone in seconds | Mission elapsed time of following call | Visibility |
|---|---:|---|---|
| [Hop, 3–7](https://apollojournals.org/alsj/a15/a15v.1473326.mpg) | 6.00 | [147:33:26](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473326) | Suit rises and falls about 21 pixels as the commander backs away. Equipment partly obscures the boots. Drill contact just before the hop can enter the window. |
| [Turn, 138–140](https://apollojournals.org/alsj/a15/a15v.1473840.mpg) | 119.85 | [147:40:32](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1474032) | The commander turns clear of the drill and stands facing the camera. No deep squat. |
| [Step back and turn, 117–128](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) | 112.90 | [147:55:06](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475506) | The pilot moves away from the antenna. The top of the pack approaches the image edge. |
| [Pickup, 71–74](https://apollojournals.org/alsj/a15/a15v.1482604.mpg) | 57.75 | [148:27:01](https://apollojournals.org/alsj/a15/a15.sta8.html#1482701) | Stem and suit are separately visible. The gloves and boots overlap dark terrain. |

Allow several seconds of timing uncertainty. The tone checks the movie clock relative to speech. It gives no precise alignment with the seismometer. The standing comparisons refer to the visible astronaut only. The turn and its standing window overlap by two seconds.

## Replay

Run `uv run --script crouch.py --check` from this directory with FFmpeg and curl installed. The [script](crouch.py) checks four video hashes and the tone positions. The [TV measurements](crouch_tv.csv) sample every 0.2 seconds. They track bright pixels above grayscale 150 in the upper 77 rows of each suit region, reporting median column and fourth-percentile row relative to a fixed reference patch. The stem patch at 72.6 seconds is matched separately. The glove interferes with that patch before the dip.

The [seismic table](crouch.csv) uses the [same gain period](solo_match.md) and checks the ten-second scores against [the existing calculation](match.py). Frames touching 0 or 1023 on any channel are omitted. Blank scores fall below 80% of expected coverage. The separate SP-only median and maximum were added after seeing clipping. They omit only frames with an SP limit hit among otherwise valid frames.
