# A change in the timing pattern at Apollo 15

**The Apollo 15 seismometer shows the February increase even in measurements that share no samples.** A control that added random single-count errors did not reproduce the pattern. The apparent opposite pattern at Apollo 16 depends heavily on one lunar night.

The [original amplitude comparison](transfer.md) measured how strongly nearby readings differed. The [timing comparison](readout.md) asks whether an upward or downward change tends to be followed by another change a fraction of a second later. The score measures how closely those products follow the typical shape at Apollo 15 through 1974. Each pair of changes starts 2–15 sample slots apart, about 38–283 milliseconds.

## Same UTC windows across the three sites

The [test](lag-test.md) predicted a positive February change at Apollo 15 and a negative one at Apollo 16. Both signs appear on the 54 dates with coverage at all three stations and offsets. They persist on the 27 later dates and after restricting every site to the same positions within each frame. All values below are fitted February minus August differences in the timing score, in squared digital counts. The rows use simultaneous six-hour windows, with midnight defined at Apollo 15.

| Site | Day before | Midnight | Day after | Midnight without the last date |
|---|---:|---:|---:|---:|
| Apollo 14 | +0.0005 | +0.0025 | +0.0006 | +0.0022 |
| Apollo 15 | +0.0536 | +0.0769 | +0.0324 | +0.0794 |
| Apollo 16 | −0.0485 | −0.0448 | −0.0273 | −0.0026 |

The final column is an extra check chosen after seeing an unusually large Apollo 16 value on September 12, 1977. That night's score was 0.815, compared with about 0.013 for the middle of the distribution. Omitting that one date removes **about 94% of the Apollo 16 midnight contrast** in this statistic. A median of pairwise slopes, less sensitive to extreme values, gives −0.0054. The Apollo 15 effect changes little with either check. Omitting one calendar year at a time gives +0.0616 to +0.0846 at Apollo 15. [All fits](lag_scores.csv)

This finding concerns the timing score. For the [original amplitude measure](influence.csv), omitting the same date leaves Apollo 15 at +11.8% and Apollo 16 at −5.3%. Across all 54 single-date omissions, the fitted Apollo 15 increase ranges from 10.3% to 12.4%. A [separate comparison at each site's own midnight](local_clock.md) also cautions against extending the seasonal interpretation across the Moon.

The last date fell during a [documented cold test at Apollo 16](cold.md). We recovered the heater commands, checked the corresponding status changes and repeated the seasonal fit at Apollo 15 after removing the frequencies most affected at Apollo 16.

## Why this matters

At Apollo 15, the ratio of the timing score to power also increased in February. Simply multiplying the entire digitized signal by a constant within each recording would leave this ratio alone. Changes in sensor response with frequency, noise inside the instrument, signal-dependent rounding and actual lunar motion could all affect it. The [second vertical channel](axes.md) still does not consistently reproduce the seasonal result. The source remains open.

## Replay

The first calculation used the Apollo 15 layout everywhere and returned no eligible three-site dates. We [recorded the correction](lag-test.md#mask-correction-before-comparing-sites) before fitting the other two stations. The [frame map](https://darts.isas.jaxa.jp/missions/apollo/format/ALSEP_Word.html) leaves different positions available. Apollo 14 has 30 short-period readings in 32 nominal slots, Apollo 15 has 28, and Apollo 16 has 29. Identify phase by the recurring gaps in valid adjacent pairs. For the common layout, retain only Apollo 15 positions. Use the same accepted blocks in both comparisons.

Use the [original weights](readout_lags.csv) at their published precision and the [same block selection](readout.md#method-and-replay), with the same minimum coverage as in the [three-site study](transfer.md). Normalize each power by its actual number of valid differences. Keep zero-power blocks for power and lag. Exclude them from the ratio only. These occur only at Apollo 14 here. The [window table](lag_sites.csv) shows counts for each mask. Rows below the initial coverage cut have no regular-block count. Regress the nightly medians on an intercept and the February cosine, reporting twice its slope. Drift-adjusted fits, year omissions, twice the median pairwise slope and omission of the last date are extra checks. The shared windows and previous use of these dates limit independence.

Run after [the three-site replay](transfer.md#replay) and [the lag analysis](readout.md#method-and-replay).

```sh
uv run --python 3.12 --with numpy==2.5.5 --with obspy==1.5.2 python -B lag_sites.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B influence.py --check
```
