# The antenna shifts in the TV picture

**As the pilot leans in during his second visit, the upper antenna appears to move to the right and spring back.** The shift is largest near the tip, smaller near the collar and absent at the lower mast and roof. The pattern is consistent with a brief deflection. The picture alone cannot establish contact.

[Watch the rover TV recording](https://apollojournals.org/alsj/a15/a15v.1475315.mpg) at 97–102 seconds. Compare 108–110 seconds, when the backpack again appears to overlap the antenna. Houston [warned the pilot to keep his backpack clear](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475506) shortly afterward. The warning gives no measurement of the gap between them.

![The upper edge moves five pixels and the collar about two while the lower mast stays steady. Two fixed pixels near the tip reverse brightness.](helix.svg)

## A check against camera movement and glare

Each entry is the median right edge in a 1.2-second window, measured in pixels from the left of the original 352 × 240 image. A higher number is farther right. The chart subtracts the first window’s median separately for each edge.

| [Clip interval](helix_windows.csv) | Upper antenna | Midway | Collar | Lower mast | Roof |
|---|---:|---:|---:|---:|---:|
| 96.8–98.0 s | 202 | 209 | 219.5 | 215 | 250 |
| 98.8–100.0 s | 207 | 212 | 221.5 | 215 | 250 |
| 100.8–102.0 s | 203 | 210 | 220 | 215 | 250 |
| 108.8–110.0 s | 203 | 210 | 220 | 214 | 249 |

* **Camera movement.** The median upper edge relative to the mast shifts 4–5 pixels using three brightness thresholds or the strongest falling edge. A simple sideways camera shift would move the lower mast too. [Decoding the original frames](helix_native.csv) without resampling gives the same five-pixel change at threshold 145.
* **Two fixed pixels.** On row 17, just above the apparent overlap, column 198 goes from bright to dark and back (221 → 46 → 184, rounded). Column 203 does the reverse (22 → 237 → 6). A new bright patch alone would leave the old one glowing.
* **Repeated overlap.** At both 98.8–100.0 and 108.8–110.0 seconds, a median of five of the fifteen upper rows show a continuous bright run at least 12 pixels wide ending on the antenna side. Only the earlier interval shows the large shift. The overlap count depends on brightness threshold. At 175 the earlier run count falls to zero.

## What this tells us about the shadow

The [speech alignment](sightline.md) puts 98.8–100.0 seconds near **17:28:52–53 UTC**. The two [suspect telemetry frames](helix_clock.csv) were at 17:28:46.374 and 46.977, followed by a bright cell, then the 248 plate count at 17:28:49.997. The next cell was bright at 17:28:56.638. Shifting the video clock two seconds either way still places the measured peak interval after the two bad frames. The precise start of any physical movement is unknown.

The observation gives a reason to consider moving hardware during a close visit. It cannot explain the earlier recording error or show what blocked the sunlight **18 minutes earlier**, when the camera was on the commander. The [mast geometry](antenna.md) also makes the helix itself a poor candidate. Motion in depth, partial occlusion, analog picture distortion, blur and compression can affect these measurements. The original film gives no second viewing angle. The windows and image regions were selected after inspection.

## Replay

Run `python3.12 -IBS helix.py --check` and `python3.12 -IBS helix_plot.py` from this folder. The [measurement code](helix.py) checks the source movie hash, uses the [same cached clip](television.py) or downloads it, and accepts `--movie FILE`. Omit `--check` to rewrite the four tables. Tested with FFmpeg 8.1.1. Other decoders can give slightly different pixel values.

[Sample](helix.csv) the steady shot from 91.5 to 119 seconds at 10 Hz. For each row in the five rectangles listed in the script, take the rightmost pixel brighter than 145 on a 0–255 grayscale or omit that row if none qualifies. Take the median across rows, then across frames. For the gradient check, maximize the difference between the pixels two columns left and two right. The five regions use zero-based coordinates and exclude their upper bounds. Consecutive images are correlated. No confidence level or physical angle is inferred.
