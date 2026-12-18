# Do the Apollo 17 eclipse delays fit a common wave speed?

**The best fits were near 40 meters per second during both eclipses.** They stayed close to that value after excluding the times of cataloged thermal events. Most of the evidence came from three short paths that share the central geophone. The outer triangle alone gave mixed results.

![The match between recordings rose most near trial speeds of 40.5 and 39.5 meters per second during the two eclipses.](shadow_speed.svg)

The [first comparison](shadow_wave.md) asked whether the short paths showed a stronger change near 1.4 seconds and the long paths near 2.4 seconds. The array spans 56–58 meters on the short paths and 96–100 meters on the long paths, using [Keil et al. 2024, Figure 1](https://doi.org/10.1029/2024EA003742). At 40 meters per second a wave takes about that long to cover those distances.

## Two ways to check the timing

We compared the four central hours with hours three to six on either side of full moon. We used 20.4-second segments with good data on all four geophones, matching the number of segments inside and outside. For each of the six pairs we averaged phase-only correlations at 3–8 Hz. A larger root mean square (RMS) value in a delay window indicates a stronger timing match there.

**Fixed delays.** Take the change in RMS near the expected delay and subtract the change after swapping the short and long delays. Average those differences over the six pairs. Both eclipses ranked above all four regular full moons with sufficient coverage. [The days immediately before and after each eclipse](shadow_days.md) also scored lower.

| Events excluded | November 6, 1976 | April 4, 1977 | Highest ordinary full moon |
|---|---:|---:|---:|
| None | .00230 | .00210 | .00089 |
| Lunar module candidates | .00137 | .00250 | .00010 |
| All catalog classes | .00213 | .00269 | .00081 |

**A range of speeds.** For each trial speed from 25 through 70 m/s in 0.5 m/s steps, use the actual pair separation divided by the speed. Take the RMS within 0.25 seconds of that delay on both lag signs. Average the inner minus outer change across all six pairs. The graph shows this second measure, with no exclusions and without subtracting the swapped windows.

| Trial speed giving largest change | November | April |
|---|---:|---:|
| Whole sample | 40.5 m/s | 39.5 m/s |
| Exclude module candidates | 39.5 m/s | 39.5 m/s |
| Exclude all catalog classes | 39.0 m/s | 39.5 m/s |
| Rotate one record by five segments, whole sample | 57.0 m/s | 26.0 m/s |

The peak changes in the whole sample were .00242 and .00214. After the time shift the largest changes anywhere in the scan were .00087 and .00020. An ordinary September full moon also peaked at 40.5 m/s with a smaller change of .00085. The trial values summarize which delays fit the recordings. A broad frequency band, an unknown mixture of directions and shared receivers limit how precisely we can infer wave speed.

## Did one geophone drive the result?

[Separating the two distances](shadow_subset.csv) showed that **the three pairs involving G3 carried most of the contrast**. The eclipses ranked first and second on the short paths. The long paths ranked April second and November fourth among six dates. After all catalog cuts the November long paths ranked last. In the full sample, dropping G1 or G2 still put the eclipses in the top two. Dropping G3 or G4 changed that ranking. Removing G3 also removes every short path, so this test cannot distinguish geometry from an effect specific to that receiver.

We compared the [8,101 events in the Tamama et al. catalog](thermal_sources.md) with the geophone segments. For every applicable event we removed all segments overlapping two minutes before through six minutes after its average pick. Each eclipse started with 704 segments per region. The full exclusion left 373 in November and 413 in April. Four of six November pairs and all six April pairs then showed a positive increase at the expected delay. Unidentified events, longer tails and contributions from hardware remain possible.

## Limits and replay

We set the [speed and exclusion rules](shadow-speed-plan.md) after seeing the fixed delays. The receiver omission test followed the scan. The two eclipses were already known to show extra energy. This is a timing check on two dates. A cooling lander can send vibrations through soil. This result cannot tell which object moved first or explain an annual change at a different landing site.

[All dates](shadow_speed.csv) · [Every pair](shadow_speed_pairs.csv) · [All trial speeds](shadow_speed_scan.csv) · [Timing code](shadow_speed.py) · [Receiver omissions](shadow_subset.py)

Use the [geophone recordings](shadow_wave.md#method-and-replay) and the [thermal catalog setup](thermal_sources.md#replay). The scripts use the same Python environment.

```sh
python -B shadow_speed.py --check
python -B shadow_subset.py --check
```
