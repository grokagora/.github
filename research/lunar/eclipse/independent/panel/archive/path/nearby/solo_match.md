# The same comparison on the first day

**Both solo efforts were stronger on the short-period channel than their matches after the core was free. There were very few matches.** A separate comparison with the earlier work around the station failed its coverage requirement. We cannot use the extra vibration to identify the buried core.

For the first attempt at 18:03:49 UTC on August 1, two later ten-second intervals had similar readings on each of the three long-period axes. For the second attempt, there was only one.

| August 1 journal time | Short-period score | Matched starts after recovery on August 2 UTC | Matched median | Excess |
|---|---:|---|---:|---:|
| 18:03:49 | 77.47 | 09:55:07 and 10:00:57 | 63.41 | +22% |
| 18:04:07 | 85.24 | 10:00:47 | 35.53 | +140% |

All three later windows are during disassembly or photography in the [task timeline](stages.md). Neither solo effort had a match among the seven other nearby speech starts that did not overlap an effort. The two example ratios depend on a small number of observations from another day.

## What about the time near the solar cells?

The earlier [station visits](../README.md) include movement near the seismometer and work on a different hole. We [fixed the comparison](https://github.com/grokagora/.github/blob/6ee1ea1/research/lunar/eclipse/independent/panel/archive/path/nearby/solo-match-test.md) before measuring the matches. Of 189 complete ten-second blocks, 179 had sufficient coverage. **Only one of the two solo efforts and five of the twelve counting calls found a match.** All six were stronger than their matched medians. We required both solo efforts and at least eight counts.

Moving the grid start from zero through nine seconds, only one alignment supplied matches to both solo efforts. Four alignments had at least eight matched counting calls. No alignment met both coverage requirements. At the original start, tightening the allowed ratio per axis from 1.25 to 1.15 leaves no matches to the station visit. Relaxing to 1.50 includes all fourteen targets. Both solo efforts and ten of the twelve counting calls are stronger at that wider tolerance.

## Was the gain the same?

The [instrument settings](effort_gain.csv) record a short-period gain command, octal 067, on August 1 at 16:59:48.202. The [gain indicator](../night/gain.md) read 54 before it and 110 at 17:00:14.162. All 102 readings from then through the end of the two intervals we checked were 109 or 110, in the −20 dB range. The [horizontal and vertical indicators](motion.md) stayed in the −10 and 0 dB ranges, respectively. These are intermittent samples taken on two different days.

We repeated the comparison after discarding all station blocks starting before 17:00:15, keeping the grid fixed. The same six efforts had matches and all six were higher. For the count at 09:49:37, this removes a comparison just after the gain command. The new comparison uses only 17:23:12. This additional check does not solve the shortage of close matches.

[Every comparison](solo_axes.csv) · [Grid and tolerance checks](solo_match.csv) · [August 2 results](match.md) · [Earlier film and radio](solo.md)

Run `uv run --script solo_match.py --check` from this folder. The [code](solo_match.py) uses the [same channel measures](match.py) and ten-second windows, centered on the solo calls and forward from the counting calls. The four settings are read from word 33 in slots 23, 38, 54 and 68. The first interval is 16:58:42–18:05:01 UTC on August 1 and the second is 09:43:36–10:10:42 on August 2.
