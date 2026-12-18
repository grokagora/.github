# Did the rocket comparison work on other recordings?

**Six of the twenty closest matches lined up with cataloged lunar events.** The figure was two of twenty when we shifted the timing between sensors. The [first analysis](impact.md) found eighteen of twenty while developing the method. The new result met our prediction but the much lower hit rate changes how useful the comparison looks.

The best match began at noon UTC on April 30, 1976. Seven minutes earlier, the [Apollo catalog](../../../../../../events.csv) lists a grade A meteoroid impact visible on both vertical channels at Apollo 15. The similarity score was 0.956 on a scale from −1 to +1. The preceding half-hour, which contained the catalog time, had only 50 clean blocks and missed the coverage threshold. The test identified a matching pattern after the listed time. It does not locate the first arrival.

## A test on 175 other hours

We [fixed the rules](impact_validation_plan.md) before comparing the two sensors on these hours. The short-period measurements were already part of a [forecast test](between.md). The dates come from 31 familiar lunar nights, but none of these hours overlap the six-hour midnight windows used to develop the comparison.

We ranked each half-hour by how closely its two vertical recordings resembled the [timing after the Apollo 16 upper-stage impact](impact.md). A match required a cataloged deep moonquake or meteoroid impact starting in that half-hour or the preceding one. Any grade or station qualified. Of 350 intervals, 347 had at least 60 usable paired blocks.

| Intervals selected | Aligned timing | Shifted timing |
| --- | ---: | ---: |
| Top 10 | 4 of 10 | 0 of 10 |
| Top 20 | 6 of 20 | 2 of 20 |
| All eligible | 40 of 347 | 40 of 347 |

The primary prediction was that the top twenty would exceed both the shifted ranking and the overall rate of 11.5%. They did, but fourteen of the top twenty lacked a matching catalog start. A high score alone cannot identify an impact or establish a previously unknown event. Two adjacent intervals can share one catalog entry. The catalog also draws on the same station network.

[All intervals](impact_validation.csv) · [Hit rates, distinct catalog entries and nights](impact_validation_ranks.csv)

## Does the timing explain the February rise?

On the same 31 nights, the recording's 3–8 Hz power rose a fitted **28.4% from August to February**. Its logarithm correlated +.605 with the February curve. The timing similarity correlated +.062. Keeping the strength of the matching component as well as its shape gave +.050. After removing the February curve and an intercept, the two timing measures correlated +.160 and +.033 respectively with log power.

The comparison uses frequencies below 2 Hz. Even the known rocket impacts gave [weak agreement in the higher band](impact.md). These results leave open whether the annual signal comes from ground movement, an instrumental effect or a combination.

[Nightly means](impact_validation_nights.csv) · [Fits and residual correlations](impact_validation_annual.csv)

## Replay

Run the [hourly reader](between.md#replay) and use the [expanded catalog extract](../../../../../../events.csv). The [script](impact_validation.py) verifies the original SHZ hashes and obtains the Apollo 16 reference and [additional MHZ records](impact_validation_sources.csv) if absent. We used ten existing PDS daily files covering eleven hours and EarthScope for the remaining 164. The second command uses EarthScope hourly clips for all 175 hours. It reproduced every output table. The two sources distribute the same telemetry.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B impact_validation.py --check
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B impact_validation.py --hourly --check
```

Use the original 0.2–2 Hz similarity, projection and five-block shift on disjoint half-hours. Rank the original and shifted scores separately. For the seasonal comparison, first average eligible scores within each hour. All 175 hours had at least one usable interval. Take log power from the original hourly spectral table. Average each measure within each side of midnight, then give the two sides equal weight. Fit the fixed February cosine at each midnight with one intercept and equal weight per night. This simpler comparison omits the per-offset intercepts used in the original forecast analysis.
