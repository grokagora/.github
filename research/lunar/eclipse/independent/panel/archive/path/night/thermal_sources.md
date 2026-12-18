# Did Apollo 17’s suspected rock fractures track the Hadley signal?

**The best available candidates were scarce in darkness.** Of 45 Apollo 17 events attributed to nearby boulders, 43 fell in the modeled daytime. None occurred in the 40 hours when we compared the Apollo 17 geophones with the Apollo 15 seismometer. A separate clue survived the exclusions. Even in hours well away from cataloged events, the Apollo 17 geophones reproduced a [known 1.39-second delay](ground_array.md).

[Tamama et al. 2025, sections 5.1–5.3](https://doi.org/10.1029/2024JE008921) used differences in arrival time or amplitude across four geophones to suggest several nearby boulders as sources. They also considered the lunar module and other possible sources. These are candidate identifications. Their 6,475 remaining events could include natural thermal moonquakes. We kept that group separate.

| Modeled phase at Apollo 17 | Boulder candidates | Module candidates | Other events |
|---|---:|---:|---:|
| Early daylight | 24 | 949 | 2,002 |
| Late daylight | 19 | 114 | 3,035 |
| Night | 2 | 518 | 1,438 |
| Within the 40 shared hours of night alone | 0 | 4 | 3 |

The last row is a subset of night. The first three rows cover the full catalog, including partial phases at the beginning and end. The late daylight interval spans roughly seven Earth days, ending as the lunar night starts. The concentration in daylight is consistent with the authors’ observations. The completeness of the catalog can vary with noise and source location.

## Did earlier events predict the next night?

For seven Apollo 15 midnights from September 1976 to March 1977, compare the logarithm of the [six-hour 3–8 to 10–26.5 Hz power ratio](power_ratio.md) with the number of events per nominal Earth day in the corresponding Apollo 17 intervals. Later events could not cause the earlier readings.

| Event group | Prior early daylight | Prior late daylight | Following early daylight | Following late daylight |
|---|---:|---:|---:|---:|
| Boulder candidates | −.17 | +.04 | +.60 | +.65 |
| Module candidates | −.66 | +.47 | −.64 | +.03 |
| Other events | −.32 | +.25 | −.40 | +.04 |

The boulder count in the preceding late daylight interval gave correlations between −.09 and +.20 when we left out individual nights. The stronger association with the following daylight does not support a simple story in which prior rock cracking predicts Hadley’s signal. On the eight complete nights only two had a boulder candidate. Rates of module and other events correlated −.80 and −.43 with Hadley. After removing a linear trend these correlations were −.64 and +.05. In just the 40 shared hours, the module rate gave −.62. Restricting that comparison to the 33 hours with at least 90% of segments available gave −.06.

The two sites have different solar times, geology and instruments. The overlap spans less than a year. A lack of agreement cannot rule out small cracks local to Hadley or establish what caused the annual rise.

## Does the geophone delay depend on known events?

We followed the [planned count comparison](thermal_sources_plan.md) with an exploratory test. We removed hours containing events of **any** of the three classes at Apollo 17 and then widened the exclusion by half an hour on each side.

| Hours retained | RMS near 1.4 s | Shifted control | Correlation of delayed strength with Hadley | Correlation of the sites’ power ratios |
|---|---:|---:|---:|---:|
| All 40 | .00790 | .00175 | +.08 | +.81 |
| 35 with no cataloged arrival | .00795 | .00159 | +.25 | +.26 |
| 29 with a 30-minute margin | .00781 | .00181 | +.02 | +.09 |

The peak remained at 1.3855 seconds on the sample grid in both alternating sets of nights for all three comparisons. That is consistent with a real delayed wave field at Apollo 17. Its strength still tracked Hadley poorly. The ratio comparison relies on which hours survive.

How much does dropping whole hours matter? Of the 216,000 ways to drop eleven hours while preserving the number retained per night, 6,650 produced a ratio correlation as low as the observed +.09 or lower. Of 330 that also preserved the total kept at each time of night, 15 did. These choices overlap and differ in coverage. This is a sensitivity check, not a significance test.

**Removing just the event minutes barely mattered.** Removing all 20.4-second geophone segments touching the two minutes on either side of each arrival retained all 40 hours. The ratio correlation was +.809, compared with +.810 before the cut. Expanding that to five minutes caused one August hour to miss the coverage requirement. The correlation fell to +.544. Omitting that hour without trimming any other samples gave +.543. These changes give little reason to attribute the apparent agreement to the event waveforms themselves. Undetected events and longer tails remain possible.

## Replay

[Phase counts](thermal_source_phases.csv) · [Shared hours](thermal_source_hours.csv) · [Count comparisons](thermal_source_fits.csv) · [Wave timing](thermal_source_waves.csv) · [Nightly comparisons](thermal_source_comparison.csv) · [Hour exclusions](thermal_source_drop.csv) · [Segment exclusions](thermal_source_trim.csv)

Run the [Apollo 17 geophone replay](ground_array.md#replay) first. Use the same environment with Python 3.12, ObsPy 1.5.2 and NumPy 2.5.5.

```sh
python -B thermal_sources.py --check
python -B thermal_source_drop.py --check
python -B thermal_source_trim.py --check
```

[The catalog reader](thermal_sources.py) downloads five files from the version 1.3.0 repository accompanying [the archived analysis](https://doi.org/10.5281/zenodo.15707792). It verifies their hashes and checks that every high-quality event has one class and a consistent mean arrival time. Use the published thermal boundaries, including the start and excluding the end of each interval. Require the entire phase to be within the hourly archive bounds for the correlations. Each night enters once. Blank scores indicate fewer than three nights with events or no variation. The omission columns remove nights chronologically. In the shared-hour count fits subtract the signed offset means from the log Hadley ratio before averaging by night. The omissions retain those original means.

The Caltech file index lists 6,061 hourly sets of four geophone records. In 262 hours all four compressed files were smaller than 10,000 bytes. None contained a cataloged arrival. This screen flags possible gaps and gives no guarantee that other hours are complete. Excluding these flagged hours from the time denominators changed the preceding late daylight boulder correlation from +.04 to −.05. No count in this analysis measures the underlying fracture rate directly.

[The hour check](thermal_source_drop.py) refits the six signed time-of-night adjustments after each exclusion. [The shorter cuts](thermal_source_trim.py) use nominal segment times at Apollo 17 and keep the original Hadley measurements for each surviving hour. The cuts test the contribution to the geophone estimates. They do not measure transmission of individual waves between sites.
