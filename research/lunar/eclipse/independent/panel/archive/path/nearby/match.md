# Can we separate the stuck core from the astronauts?

**The seismometer picked up extra short-period motion during the counted efforts, even when three other channels moved about as much. We cannot assign that excess to the shaft.** A pattern learned from the day before failed to recognize most of the pulls. A planted boot pushing harder into the soil is still a plausible source.

![Short-period change at each call compared to matches from two periods, including calls with no match](match.svg)

## A comparison using the other three channels

For each of the [twelve counting calls](voice.md), find ten seconds with a similar amount of shaking on each of the three long-period axes. Then look at the fourth channel, which responds to faster motion. This holds one measurable consequence of movement roughly constant. We have no measurement of the force under either astronaut’s boots.

| Comparison | Counts with a match | Distinct comparison windows used | Counts above their matched median | Median excess |
|---|---:|---:|---:|---:|
| After the core was free | 8 of 12 | 19 | 8 of 8 | +62% |
| Other crew calls during recovery | 9 of 12 | 21 | 8 of 9 | +23% |

Both passed the [criteria set before matching](https://github.com/grokagora/.github/blob/93af5a6/research/lunar/eclipse/independent/panel/archive/path/nearby/match-test.md). The strongest count at 09:47:44 UTC has **no match in either comparison**. At the final count, 09:51:52, the short-period score was 99.17 against 46.19 for two later matches. The ten seconds include the crew rising, freeing the stem and starting to tip it. [Video of the release](https://apollojournals.org/alsj/a15/a15v.1641702.mpg) shows this around 50 seconds. A [brisk walk](boots.md) later produced a larger five-second long-period score than the release.

[Both solo efforts the day before](solo_match.md) were also stronger than their matches after recovery, but they had just two and one comparison windows respectively. A test against movement during the earlier station visits had too few matches.

## How specific is the excess?

Ordinary calls during recovery also tend to exceed later matches, with a median excess of 20% across 39 matched calls. Much of the contrast between jobs could reflect distance from the sensor or the way the crew worked in each place. The comparison within recovery is more informative and more fragile.

* Requiring ten seconds between starts separately among counts and among eligible ordinary calls leaves only **three** counts with a match during recovery. Two are higher. Against later blocks, seven still have a match and all seven are higher.
* Move the grid of later blocks through all ten whole-second alignments. Median excess ranges from 51% to 109%, with 6–12 counts matched. Moving the grid changes which counts have a match.
* Slide the entire speech schedule around the 501-second extraction interval, keeping its labels and spacing. **26 of 501 placements** including the original meet both sets of criteria. Eight of these are the original time through seven seconds later. Fifteen placements equal or exceed the original median ratio against later blocks and 48 do so within recovery, counting all placements regardless of coverage.
* Tightening the allowed ratio on each axis from 1.25 to 1.15 leaves only five matches against later activity and four within recovery. At 1.50 all twelve have a match in each pool. Twelve and eleven respectively exceed their matched medians.

These are sensitivity checks on a known event. Speech starts overlap, comparison windows can recur, and the activities change over the nine minutes. The rotations do not give independent trials or a probability that the core caused the motion.

## Does the waveform repeat across days?

We fixed a [separate shape test](https://github.com/grokagora/.github/blob/369c2dd/research/lunar/eclipse/independent/panel/archive/path/nearby/shape-test.md) before computing the new scores. Learn how the short-period trace at two [solo efforts on August 1](solo.md) differed from other calls that day, after removing scale. Apply those same weights to the team effort on August 2.

| August 2 test | Shape learned on August 1 | Short-period strength |
|---|---:|---:|
| Counting calls above the median of 71 other starts | 4 of 12 | 12 of 12 |
| Fraction of count versus other pairs favoring a count | 351 / 852 (41.2%) | 712.5 / 852 (83.6%) |
| Counts without a detected camera pan above that median | 1 of 2 | 2 of 2 |

The solo examples themselves agreed poorly. Their difference vectors relative to the other calls had a cosine of 0.095. At the nominal video alignment the five-second film test **did** favor the release. Its shape score was 0.597 against 0.197 for tipping, 0.061 for carrying and 0.323 for walking. Shift the release window two seconds later and its score falls to 0.265, below the walk. Including frames at the digital limits still gives 351 of 852 wins on shape and 710.5 on strength. The predefined test required both film and speech to pass. It failed.

## Replay

[Four channel measurements](axes.csv) · [Every match](match.csv) · [Spacing checks](spacing.csv) · [Rotations](rotations.csv) · [Shape scores](shape.csv) · [Weights](weights.csv) · [Earlier work](prior.md)

Use the [same two tapes](solo.md) and [technical transcript](voice.md). In this directory run

```sh
uv run --script shape.py --check
uv run --script match.py --check
uv run --script rotations.py --check
python3.12 -IBS match_plot.py
```

[Matching](match.py) uses the median over frames of each channel’s RMS change between adjacent samples. Discard frames touching a digital limit on any of the four channels. All 12 counts, 45 other speech starts clear of counting windows and 111 later blocks retain at least 80% of nominal frames. Require control divided by count to lie between 0.8 and 1.25 on each long-period axis. Divide each count’s short-period reading by the median among its eligible controls, then take the median across matched counts. The [1972 task boundaries](stages.md) set the end of recovery. Leave ten seconds after that before starting the later grid. [Rotations](rotations.py) move starts modulo 501 seconds and recalculate ordinary calls that do not overlap any shifted count. Each ten-second measurement continues forward on the actual tape.

[Shape](shape.py) uses short-period frames only. For each of twelve lags, take the normalized dot product of observed sample pairs after subtracting the frame mean. Take the median at each lag. Project the resulting twelve numbers onto the unit vector from the average other-call profile toward the average solo profile. Ten-second windows are centered on August 1 starts and run forward on August 2. At least seven frames survived in each five-second window and every window exceeded 80% of nominal coverage. Coverage is the frame count divided by the nominal duration times the frame rate. A five-second window can contain nine frame starts even though the average is 8.28. Tied pairs get half credit.
