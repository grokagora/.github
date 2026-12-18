# Matching lunar nights by the instrument’s resting level

**On all eight pairs of lunar nights with nearly identical baseline readings, the Apollo 15 seismometer showed larger fluctuations on the February side of the year.** The median increase was 6.9%. Two of the differences were below 1%. Swapping which samples we used to match the nights gave seven increases and a tie.

This is a test of the [yearly pattern](README.md) in the instrument, where most changes are only one digital count. A slight shift in the input can change how often the reading crosses the next rounding threshold. The earlier analysis adjusted for a linear dependence on the average reading and separately for distance to the nearest integer. Matching **the actual level** also lets the steps vary in size at different parts of the scale.

## The same pairs on other recordings

We matched the nights using the mean digital level in alternate ten-second blocks at local midnight. We compared fluctuations in the blocks left out. Then we kept the same eight night pairs and checked the full six-hour recordings one and two Earth days either side. For the last column we started over and matched by the level in each new recording.

| Time relative to local midnight | Original pairs with larger fluctuations toward February | Median increase | New matches with larger fluctuations toward February |
|---|---:|---:|---:|
| Two days before | 7 of 7 | 6.3% | 8 of 8 |
| One day before | 6 of 6 | 6.8% | 5 of 7 |
| Midnight | 8 of 8 | 6.9% | 8 of 8 |
| One day after | 8 of 8 | 4.2% | 6 of 9 |
| Two days after | 8 of 8 | 6.7% | 6 of 6 |

The 29 available comparisons around midnight repeat measurements of eight pairs. Three of the possible 32 lack coverage. The median change across the 29 is 6.1%. **Only five of the 29 still have average levels within a tenth of a count** using all blocks in the new recording. The same dates preserve the ordering more consistently than matching fresh pairs. We had already seen the broad pattern on these recordings. The comparison is exploratory.

[All pairs and changes](offset_pairs.csv) · [Digital levels and fluctuation by date](offset_days.csv) · [Fits within narrow ranges of the digital level](offset_fits.csv)

## How much difference does matching make?

Across 75 usable midnight recordings, fitting the February cosine to the log fluctuation gives an 11.4% February increase over August. Comparing only within bins a tenth of a count wide gives 8.7%. Only 49 dates have another date in their bin. Bins of 0.2, 0.3, 0.5 or 1.0 counts give 7.9–8.5%. The fit is weakest one day after midnight, where 5.5% falls to 0.6% with bins a tenth of a count wide.

The data weigh against the entire increase coming from a shift in digital baseline. The true analog input, temperature, gain and signal shape can still differ. The baseline itself can depend on vibration. Some pairs span years, and the February side is earlier in seven of the eight midnight pairs. These results cannot establish whether the ground moved more.

[Adding a linear trend for elapsed time](dated.csv) to the tenth-count comparison leaves an 8.35% increase. Omitting one calendar year at a time gives 6.44–8.91%.

## Replay

Run after the [sampling study](sampling.md). The [script](offset_pairs.py) checks all 380 source hashes in [the manifest](sampling.csv). Use the [regular block criteria](spectrum.md) and omit ten-second blocks with an adjacent change over eight counts. Require 1,080 surviving blocks. February 1977 misses that threshold at midnight, with 1,048.

For each block take the average valid reading and the RMS change over truly adjacent valid readings. Split surviving blocks in order, counting the first as odd. Take the median of odd-block averages for matching and the median even-block RMS for comparison. Classify dates by a cosine peaking on February 1, 1972, period 365.2422 days. Match values ≥0.5 to values ≤−0.5, roughly a four-month window around each extreme. Take the closest baseline match first and keep taking the next closest unused pair within 0.1 count. Other widths and the reverse split are included. The fixed comparisons away from midnight use all surviving blocks.

For the fits subtract each bin’s average from the February cosine and from log fluctuation. Regress the latter on the former and exponentiate twice the slope to estimate the February to August ratio. Bins start at integer multiples of each width. Width zero denotes a single pooled estimate.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B offset_pairs.py --check
uv run --python 3.12 --with numpy==2.5.5 python -B dated.py
```
