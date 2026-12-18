# Did the eclipse signal travel through the lunar ground?

**Four Apollo 17 geophones recorded a stronger match at delays consistent with surface waves during two eclipses.** They also recorded four ordinary full moons with enough coverage for comparison. Both eclipses ranked ahead of all four on the timing measure. The result supports a contribution from motion traveling through the ground at this site. It cannot tell us whether rocks, soil or lunar hardware started the vibrations.

[Travel times and individual sensors](shadow_speed.md) · [Same hours one day earlier and later](shadow_days.md)

We knew from [earlier work](../../../../geophones.md) that the four geophones registered large increases in broadband energy. The new question was whether the delay between sensors matched their spacing. If the records only grew louder independently, a repeatable delay would be harder to explain.

## A delay that depends on distance

The Apollo 17 array had three outer sensors and a fourth, G3, near the middle. [Keil et al. 2024, figures 1–3 and 6](https://doi.org/10.1029/2024EA003742) describe the array and the known surface-wave arrival near 1.4 seconds between G3 and G4. As a check on the [3–8 Hz band](ground_array.md), we averaged phase-only correlations at absolute delays of 1.15–1.65 seconds. This measures timing consistency. It discards amplitude information.

| G3–G4 comparison | November 6, 1976 | April 4, 1977 |
|---|---:|---:|
| Fraction of solar disk covered at peak | 36% | 91% |
| Delayed match in outer hours, RMS | .01421 | .01579 |
| Delayed match near eclipse, RMS | .01914 | .01997 |
| Change in delayed match | +34.7% | +26.4% |
| Change after shifting one geophone, RMS difference | +.00001 | −.00018 |
| 3–8 Hz power change | +98.6% | +396.3% |
| 10–26.5 Hz power change | +72.3% | +422.5% |
| Change in power ratio | +15.2% | −5.0% |

Both delay directions strengthened. The peak in the positive target window fell at 1.3855 seconds during each eclipse, the same sample as in the [earlier lunar-night average](ground_stacks.csv). Agreement with that earlier waveform increased most on the two eclipse dates. Changes in two adjacent delay regions were smaller. Zero-lag correlation fell on both dates. A check that retains only differences between opposite lag signs rose in November and fell in April. We cannot explain the result from a consistently stronger one-way wave.

The two eclipses did **not** give consistent changes in the ratio of the two bands. These power estimates use geophone voltages. The [Apollo 15 comparison](shadow_bands.md) uses differences between digital seismometer readings. Neither instrument directly measures thermal stress.

## A check with the other five pairs

After inspecting G3–G4 we fixed a second comparison. The three pairs connected to the middle sensor span 56–58 meters. The three outer pairs span 96–100 meters. We used the original region centered on 1.4 seconds for the short pairs and a second centered on 2.4 seconds for the long ones. These centers correspond to roughly 40 meters per second. They define test windows, not a velocity estimate. The long pairs have poorer signal quality.

Every pair showed an increase at its assigned delay in both eclipses. When we exchanged the short and long windows, several pairs still showed increases. We therefore compared the average change for the five additional pairs with and without that swap.

| Mean increase in correlation RMS across the other five pairs | November eclipse | April eclipse | Highest of four ordinary dates |
|---|---:|---:|---:|
| Predicted delays | .00179 | .00244 | .00141 |
| Swapped delays | .00065 | .00059 | .00089 |
| Predicted minus swapped | .00115 | .00185 | .00053 |

Agreement with the shape of the delay curves from the outer hours of other, uneclipsed dates also increased most on the eclipse dates. This held after retaining the original voltage amplitudes. Both tests share data, and the five pairs share geophones with each other or the first pair.

## Could unequal coverage or a few loud events explain it?

Shorter averages can have larger chance correlations. We repeated the distance comparison across all six pairs using an equal number of segments inside and outside, valid on all four instruments. We tried each geophone in turn as the center. **Both eclipse dates favored the actual center, G3.** They also ranked first and second among the six dates on its score. Both results held after removing [Grade A catalog events](https://data.caltech.edu/records/d7mk4-f8t44) with two minutes on each side.

This did not identify eclipses uniquely. Two ordinary dates also favored G3 after the cut. In a set of six dates there are only 15 ways to choose the top two. The dates were already familiar from the broadband work. Six pairs on one array do not provide six independent experiments. The result is evidence for a propagating component in these recordings. The separate annual pattern at Apollo 15 remains unexplained. A [thermal event caused by lander components](https://doi.org/10.1029/2022JE007704) could also send waves through the ground.

## Method and replay

The plans were recorded locally in sequence before the corresponding calculations. Each follow-up used findings from the previous step.

- [G3–G4 plan](shadow-wave-plan.md) · [Coverage](shadow_wave_coverage.csv) · [Measurements](shadow_wave_levels.csv) · [Differences](shadow_wave_change.csv) · [Lag curves](shadow_wave_lags.csv)
- [Other pairs plan](shadow-array-plan.md) · [Coverage](shadow_array_coverage.csv) · [All pairs](shadow_array.csv) · [Averages](shadow_array_average.csv)
- [Equal exposure and catalog plan](shadow-check-plan.md) · [All four possible centers](shadow_check.csv)

Use the [Caltech v2 archive](https://data.caltech.edu/records/d7mk4-f8t44), [almanac dates](../../../../../moons.csv) and [original regional windows](../../../../lspe-plan.md). The central four hours span two hours either side of full moon. Pool hours three through six on each side as the outer reference. January and March 1977 missed the minimum 75% coverage in either the central or outer region. Both eclipses retained 99.7% in each region.

Take 176 non-overlapping segments of 2,400 samples per hour, trimming 4.8 seconds per end. Account for shared half-second and one-second start offsets. Use the segment midpoint to assign times. Reject nonfinite data and constant runs of at least two seconds in either record. Demean and Hann-taper, then use phases of Fourier coefficients from 3 to below 8 Hz. Multiply one spectrum by the complex conjugate of the other, average over segments and transform back to lag. Shift by five accepted segments for the control. Take the RMS of the stacked curve over each delay region with both signs combined. For the separate power measurements, take each geophone’s median segment power in squared millivolts and combine by geometric mean. The change tables give power factors and arithmetic differences for correlation measures.

The [first comparison](shadow_wave.py) projects the lag curve onto the earlier [nighttime template](ground_lags.csv), dividing by its sum of squares. The [other pairs](shadow_array.py) use each pair’s mean outer curve across ordinary dates excluding the evaluated date. Divide the dot product by that reference’s Euclidean length. The raw comparison keeps the amplitudes in the Fourier product and normalizes by the taper energy. The [last check](shadow_check.py) takes evenly spaced accepted segments to equalize durations. It averages the difference between changes at predicted and swapped delays. For the catalog cut, exclude segments touching the earliest arrival through the latest envelope end of each event, padded by two minutes at both ends.

Follow [the archive setup](../../../../geophones.md) for the Grade A file. The scripts use the existing LSPE cache or retrieve about 295 MB of compressed ranges and verify hashes. Use Python 3.12, ObsPy 1.5.2 and NumPy 2.5.5.

```sh
python -B shadow_wave.py --check
python -B shadow_array.py --check
python -B shadow_check.py --check
```
