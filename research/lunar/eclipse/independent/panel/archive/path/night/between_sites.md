# Did the other two Apollo stations change in the same way?

**Apollo 15’s frequency balance shifted toward 3–8 Hz around February even when we restricted the analysis to the 140 hours also recorded by Apollo 14 and 16.** Both other stations leaned the opposite way. Their estimates are much less precise. We cannot conclude that the three landing sites experienced different seasonal ground motion.

We [published the station comparison](https://github.com/grokagora/.github/blob/f485455/research/lunar/eclipse/independent/panel/archive/path/night/between-sites-plan.md) after measuring Apollo 15 and before requesting the other two sets of hourly files. We predicted that Apollo 15’s increase would exceed the other two. The central estimates met that prediction. The combined comparison still allows zero difference.

| Station or comparison | Fitted February vs August change in power ratio | Middle 95% of three-night block resamples |
|---|---:|---:|
| Apollo 14 | −20.4% | −57.4% to +66.7% |
| Apollo 15 | **+21.7%** | **+12.8% to +33.4%** |
| Apollo 16 | −21.8% | −49.0% to +17.2% |
| Apollo 15 relative to the other two together | +54.2% | −6.2% to +137.2% |
| Apollo 15 relative to Apollo 14 | +52.9% | −26.7% to +187.5% |
| Apollo 15 relative to Apollo 16 | +55.6% | +3.1% to +138.2% |

The station measure is power at 3–8 Hz divided by power at 10–26.5 Hz, calculated from changes between successive valid digital counts. For the combined comparison, divide the Apollo 15 ratio by the geometric mean of the other two ratios in each matched hour. The fitted percentage is a relative change in that quantity. It does not measure how much the Moon shook.

### How stable was the result?

- Leaving out one calendar year at a time kept Apollo 15 between +19.9% and +25.5%. Apollo 14 changed sign when 1975 was omitted. The contrast between Apollo 15 and the other two together fell to +15.8% without 1975.
- Avoiding telemetry harmonics gave +22.3% at Apollo 15 and +60.9% relative to the other two. The latter resampling range still includes zero.
- In a follow-up, leaving out any one lunar night put Apollo 15 between +19.4% and +24.4%. Removing the [September 1977 cold test](cold.md) changed Apollo 16 from −21.8% to −9.1%. Apollo 15 moved from +21.7% to +23.9%.
- We also removed seven frequency bins centered near the cold test’s 5.8 Hz oscillation from the numerator at all stations. Apollo 15 gave +21.1%, Apollo 14 −21.9% and Apollo 16 −12.2%. This removes recorded power from a band. It cannot remove all temperature effects.

The stations recorded at the same UTC hours. Their own [local midnights](local_clock.md) differ by as much as 42 Earth hours from Apollo 15’s. The instruments also differ in response, digitization and operating history. We see a reproducible seasonal association in the Apollo 15 record. A source on the Moon shared by all three sites could still produce different readings.

### How the hours were matched

From [175 Apollo 15 hours](between.md), 148 Apollo 14 and 172 Apollo 16 clips reached 180 usable regular blocks. We took only common hours and kept nights with at least two hours on each side of Apollo 15 midnight. This left 26 nights and 140 nominal hours per station. The stations can have missing data at different seconds. We used the original signed offsets, gave the same weight to each night and each side of midnight within a night, and centered a February cosine separately at each offset. The [full resampling method](between.md#replay) was applied to all three stations together. The ranges measure sensitivity to dates under those assumptions.

The wide cut drops bins within two frequency steps of 53/32 Hz multiples. The extra cold-test check drops bins 53–59 on the 53/512 Hz grid. The [reader](between_read.py) uses 30, 28 and 29 of 32 short-period positions for Apollo 14, 15 and 16 respectively.

[Every hourly value and digest](between_sites_hours.csv) · [Fits and omitted years](between_sites.csv) · [Omitted nights](between_sites_drop.csv)

Run after the [Apollo 15 replay](between.md#replay), using its environment and cache. The script retrieves missing hourly files.

```sh
python -B between_sites.py --check
```
