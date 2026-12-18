# “It’s a two-man job.”

[Those were the commander’s words](https://apollojournals.org/alsj/a15/a15.coreextract.html#1641752) before the final count. The final count began at 09:51:52 UTC on August 2, 1971. The Apollo 15 astronauts freed the drill stem seconds later. “We almost flew with it,” the pilot replied. [Watch the rover camera at 50 seconds](https://apollojournals.org/alsj/a15/a15v.1641702.mpg).

**For six of the twelve counting calls, the ground shook more over the next ten seconds than in any ten seconds during the 18 minutes 45 seconds of work after recovery.** We compared the short-period seismometer with the crew’s radio transcript. The record captures the effort as a whole. We cannot separate the vibration of the buried shaft from the astronauts pushing against the ground.

![Seismic scores at twelve counting calls. Six exceed the later maximum of 91.6 digital counts.](counts.svg)

[Download the chart](counts.png) · [Hear ten minutes of seismic data at 32× speed](core.wav) · [See the crew call times](voice.csv) · [See what the camera captured](sight.md) · [Review the historical record](prior.md)

## Why compare the next 18 minutes?

The same crew kept working on the same hardware after the stem came free. They wrestled with a vise mounted backward and a jammed footplate called a treadle. A [1972 time and motion study](https://ntrs.nasa.gov/api/citations/19730008096/downloads/19730008096.pdf#page=64) assigns 09:51:57–10:10:42 UTC to disassembly, including time spent taking photographs. The final counting window extends five seconds into that interval.

We used ten seconds starting at each [technical transcript](voice.md) time. To give later activity every chance to match it, we checked every possible set of frames in ten seconds. The score is the median frame-by-frame change on the short-period vertical channel, in digital counts. Within each frame we take the root mean square of differences between adjacent samples.

| Ten seconds during later work | Strongest score | Count starts above it |
|---|---:|---:|
| [Working the vise](https://apollojournals.org/alsj/a15/a15.coreextract.html#1642646), 10:00:46–10:00:56 | 35.5 | 12 / 12 |
| [Turning and separating the stem](https://apollojournals.org/alsj/a15/a15.coreextract.html#1642904), 10:03:04–10:04:26 | 48.5 | 12 / 12 |
| [Struggling with the treadle](https://apollojournals.org/alsj/a15/a15.coreextract.html#1643125), 10:05:25–10:06:59 | 76.5 | 8 / 12 |
| All disassembly and photography | **91.6** | **6 / 12** |

The six starts were 09:43:36, 09:43:38, 09:47:44, 09:49:49, 09:49:59 and 09:51:52. The first two overlap. Several turns include more than one count. These are twelve transcript timestamps, and we cannot assign a number of separate physical pulls to them.

## What if no frame can count twice?

Exclude the last call because its ten seconds run into disassembly. From the remaining eleven take as many nonoverlapping ten-second intervals as possible, using only the times to decide which can fit. [All four possible selections](disjoint.csv) contain nine windows. **Three or four of those nine** still exceed every later window. That holds when we discard frames that reach a digital limit. Shifting the calls together by up to three whole seconds gives two to four. Windows can still reflect the same stretch of exertion.

## What could overturn this interpretation?

* **Other speech.** Of 71 other crew starts during extraction, nine also exceeded 91.6. All nine share time with a counting window. None of the 45 clear of all counts reached that level. We found no higher ten seconds entirely clear of counts from the first countdown to the end of recovery. The result changes at five seconds.
* **A counterexample before the first count.** Extend the search back to the start of the recovery task and a ten-second interval at 09:42:39 reaches 94.9. The crew were [discussing rover television](https://apollojournals.org/alsj/a15/a15.coreextract.html#1640835). The later maximum also occurs during photography, around 09:57:15. Strong shaking alone cannot identify pulling.
* **Boots and stance.** We found [a filmed balancing pose and six downward pushes](brace.md), plus a [deep crouch at the core site](crouch.md). One downward test overlaps a solo pull in strength under modest timing changes. None provides a measurement of equivalent force at the boots.
* **Matching motion.** At each count we restricted later windows to those with similar motion on three other axes, within a factor of 1.25 on each. All twelve exceeded their matched median and eight exceeded their strongest match. For the shorter wrench-and-vise sequence there was only one matching count and none after rejecting frames at a digital limit. Effort and distance can differ between jobs.
* **Timing.** Moving all count times by up to three whole seconds in either direction leaves four to six above the full ten-second maximum. Omitting frames at a digital limit still gives six at the original times. Using five seconds instead gives six, with a different set of calls. The largest count overlaps [a camera pan](pan.md).
* **A distinct shaft signature.** The [frequency test](flex.md) failed. A [waveform learned from the solo attempts](match.md) also failed to identify most counted efforts the next day.

These checks use overlapping intervals on one instrument. We developed them after seeing earlier parts of the record. The original mission team [already reported drill-related seismic signals](prior.md). The narrower result here is the timing and size of the fluctuations relative to recorded actions.

## Replay

[Measurements at every call](threshold.csv) · [Whole seconds](free.csv) · [Matched maxima](free_matches.csv) · [All window positions](edges.csv) · [Between counts](between.csv) · [Graphic](count_plot.py)

Use the [JAXA tape](https://data.darts.isas.jaxa.jp/pub/apollo/pse/p15s/pse.a15.1.2) with the [existing decoder](pulls_check.py). In this directory run

```sh
uv run --script free.py --check
uv run --script edges.py --check
python3.12 -IBS count_plot.py
resvg --width 1600 counts.svg counts.png
```

We [specified the whole-second comparisons](https://github.com/grokagora/.github/blob/6598f64/research/lunar/eclipse/independent/panel/archive/path/nearby/free-test.md) before the new maxima. [The first pass](free.py) starts ten seconds after recovery ends. Among 1,106 complete ten-second windows, the largest score was 90.97 at 10:00:59. The median count was 91.06. The two-person vise maximum was 48.22. We also expanded each interval by three seconds at both ends.

[The follow-up](edges.py) includes the first ten seconds of disassembly and checks fractional starts. At the tape’s millisecond resolution the frames included in a window change only just after the left or right edge crosses a frame timestamp. Checking all 1,115,001 millisecond starts confirms 3,694 distinct sets of frames. The highest score is 91.62, **slightly above** the median count. The same six counting windows exceed both maxima. When checking clear intervals we also include the boundaries where overlap with a counting window changes. All tests require 80% of nominal frames. The start of a window is included and its end excluded.
