# Short-period vibration eased during both exchanges

Within [two unusually active minutes](motion.md), the short-period vertical seismometer quieted as the pilot spoke about the station. The [first interval](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1473643) runs from his bubble question to his last description of the mark. The [second](https://apollojournals.org/alsj/a15/a15.heatflow2.html#1475430) runs from his station check announcement to Houston's antenna warning.

| August 1, 1971 UTC | Before | During | After | During ÷ quieter side |
| --- | ---: | ---: | ---: | ---: |
| 17:10:43–17:11:03 | 47.27 | 27.10 | 64.64 | 0.57 |
| 17:28:30–17:29:06 | 56.16 | 33.29 | 66.16 | 0.59 |

Keeping the two exchanges 1,067 seconds apart, we moved both together in one-second steps. Only [two seconds earlier](pause_offsets.csv) gave a deeper joint dip, by less than 0.001 in the weaker ratio. The recorded timing ranks second both across 12:45–18:06 UTC (17,355 placements) and within Station 8 from 16:55:15 to 18:05:08 (2,975).

**This is exploratory.** We saw the traces before selecting these speech boundaries and tried several measures. The top ten placements lie within five seconds of the calls and share most of their samples. Neither rank gives a probability. A lull could reflect a pause in movement by either astronaut or a change in equipment activity. It cannot identify footsteps or the object casting a shadow.

[A follow-up against all 50 pilot speech starts](speech.md) lets every call choose its own duration.

## What changes the result?

* [Equal windows](pause_ranks.csv) of 20 or 25 seconds both fail. The return remains quiet into the following interval. At 30 seconds for both visits, the joint dip ranks 27th of 2,947 local placements. Moving both end times three seconds earlier or later keeps the local rank in the top two.
* Ten seconds centered on each initial call fail on both instruments. In the short-period data, the next ten seconds are quieter still. Even using the full exchanges, [long-period horizontal changes](pause_inputs.csv) increase during the return relative to the preceding window. The short-period result describes one channel over specific intervals.
* Twenty seconds after the magnetometer approach call give a ratio of 0.96, and twenty seconds after the field maximum give 1.16. Excluding frames that touch a digital limit keeps the station visits second. Excluding five seconds around every rejected frame leaves 42 frames on the return. With the coverage floor lowered to 60%, the visits rank first. A ten-second exclusion leaves only 26 frames and requires lowering the floor further to 40%.

## Replay

Run `uv run --script pause.py --check`. The [same decoder](motion.py) reads 28 [Apollo 15 SPZ words](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) per frame. Compute the root mean square of 24 changes between successive samples, skipping gaps. Take the median of those frame values in each interval and its two equal flanks, using frame-start UTC and excluding the end instant. Require 80% of nominal frames in all six segments and reject placements spanning [short-period gain command 067](../../traverse/seismic.md) within either three-segment comparison. All 72 valid gain readings from 17:00 through the end of Station 8 are 109 or 110 counts.

Divide each middle median by its smaller neighbor. Rank the larger of the two ratios from low to high. The sensitivity table also tests the median absolute sample change and the standard deviation within each frame. These are counts, without a conversion to physical amplitude.
