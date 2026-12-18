# Does February catch the Moon earlier in its night?

**Yes, by about 80 minutes at Hadley. That looks too small to explain the annual rise.** The short-period seismometer generally grew quieter as the lunar night wore on. If February measurements came sooner after sunset, they might look louder for that reason alone.

We moved the observations to a fixed interval after estimated sunset. The February increase remained **8.9% to 10.7%** across three ways of estimating when the Sun disappeared. The uncertainty in the local skyline makes the agreement useful.

## Start the clock at sunset

We compared the same 42 lunar nights from June 1972 through April 1977 using 24-hour windows. For each solar crossing we moved the center of the measurement a quarter of a mean lunar month into the night, about 177.18 Earth hours. The last two comparisons count back from the following sunrise. The original midnight uses the hour closest to minimum solar altitude.

| Center of observation | Fitted February vs August | Correlation with February |
| --- | ---: | ---: |
| Original midnight | +11.6% | .627 |
| Fixed interval after level sunset | +10.7% | .596 |
| After last light over regional terrain | +9.8% | .591 |
| After last light including local terrain | +8.9% | .617 |
| Fixed interval before level sunrise | +12.4% | .665 |
| Before first light over eastern terrain | +9.9% | .582 |

Using local terrain, the fitted increase was 4.9% in 1972–74 and 13.7% in 1975–77. Only one 1977 night met the full coverage requirement. Omitting each calendar year in turn from the combined fit gave increases between 6.9% and 10.8%. Moving the same windows two days earlier and later gave 9.9% and 9.3%. These comparisons overlap and share a search history.

## How much could a timing difference explain?

On these nights the fitted February midnight occurred 1.34 hours sooner after local sunset than the fitted August midnight. From two days before midnight to two days after, the mean change in log fluctuation was −0.0627 per Earth day, equivalent to a decline of about 6.1% per day. At that rate the timing difference alone would produce an increase of **0.35%**. This approximation assumes a smooth decline. Uneven coverage also matters. The median time of usable half-hours shifted 0.55 hours earlier in February relative to the center of the local sunset windows.

The comparison weakens one explanation based on elapsed time in darkness. It leaves open how much energy the station and surrounding terrain absorbed earlier, where cooling might generate vibration, and whether the instrument itself changed sensitivity. Counting back from sunrise checks another choice of time origin.

## Skyline uncertainty

[The regional model](../../../../../geometry/terrain.md) to the west gives a crest at about 1.6° from roughly 210 m away. Adding the first 750 m of the [2 m LROC terrain model](https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO15) raises the estimated skyline to about 5.5°. The [last-light estimates](twilight.csv) differ by 8.5–8.6 hours. Small errors in the ground near the station, position and instrument height can matter greatly. Both models use a ground-level observer. The exact moment a particular part of the apparatus entered shade is unknown.

[The script](twilight.py) reverses the existing solar limb search to locate the last light before night. Trace western rays from azimuth 264° to just under 276° at 0.01° spacing, from 60 m to 95 km at 15 m intervals. The local variant takes the higher of the regional and near-field profiles at each azimuth. Level crossings use the solar center at zero altitude. All 46 eastern first-light times in the previous terrain table reproduced to the recorded second.

## Replay

Use the [original half-hour archive](README.md#reproduce) and [terrain inputs](../../../../../geometry/terrain.md#reproduction). The first run requests strips of the same SLDEM2015 Apollo 15 tile covering the west. It verifies the crop and label digests. Pass `--west-cache DIR` to change the western crop cache.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 --with spiceypy==8.4.0 python -B twilight.py --check
```

Of 67 candidate nights, retain only those with at least half the possible complete half-hours in all 18 windows per duration, covering six time origins and three offsets. Exclude eclipse dates and adjacent UTC dates. Use the median log first-difference RMS of the retained half-hour summaries without a solar-phase correction. Fit an intercept and the original February cosine evaluated at the same midnight under every clock. A slope b gives 100 × (exp(2b) − 1) percent. [Window measurements](twilight_windows.csv) include coverage and timing offsets. [All scores](twilight_scores.csv) include 12- and six-hour checks with their own matched sets.
