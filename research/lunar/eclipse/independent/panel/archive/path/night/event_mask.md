# Does the February rise survive cutting out known events?

**Yes. On 68 Apollo 15 nights, the February increase was 25.3% with the catalogued intervals included and 27.6% after cutting them out with half an hour on each side.** The quantity is the ratio of power in changes between readings at 3–8 Hz to power at 10–26.5 Hz. The comparison uses the same nights before and after each cut.

| Extra time removed on each side | Matched nights | Original February vs August | After cuts | After cuts, 1975 onward |
|---|---:|---:|---:|---:|
| None | 75 | +25.2% | +26.5% | +15.3% on 33 nights |
| 10 minutes | 73 | +25.7% | +27.7% | +14.7% on 32 nights |
| 30 minutes | 68 | +25.3% | +27.6% | +13.4% on 30 nights |

The largest cut left 112,470 of 138,402 ten-second blocks on those 68 nights. The fitted February minus August difference in the 3–8 Hz band alone went from 0.0691 to 0.0715 squared counts. Across the 30 later nights the ratio increase changed from 14.3% to 13.4%. This is an exploratory check on previously studied recordings. The recorded events are a poor explanation for the whole effect. Small undetected disturbances and longer tails remain possible.

## Why these events?

[Onodera 2024, Figure 8, Table 2 and §4.2](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JE008153) interprets types 1–4 as the lunar module responding to temperature. Types 1 and 2 have energy near 4 Hz. Type 5 has a longer tail and may reflect thermal changes in rocks or soil. These are source hypotheses. The windows record times used for analysis, which can include multiple signals.

Across all 76 six-hour windows, 46 intersected at least one candidate lander event. We found 16 type 1, 37 type 2, two type 3, no type 4 and two type 5 windows. We also removed type 0, unclassified events and every other listed class. The [corrected Apollo 15 catalog, version 2.0.0](https://doi.org/10.5281/zenodo.25310670), supplies 10,060 timed windows. This replay checks the file hash and verifies the year and day of every start time.

## What could distinguish the sources?

A peak near 4.5 Hz cannot locate the source. [Nunn et al. 2021, Figure 6](https://iopscience.iop.org/article/10.3847/PSJ/abd63b) already report that peak at Apollo 15. [Apollo 17 geophones](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2007JE003016) recorded coherent 4–9 Hz energy between separate instruments. [Tamama et al. 2025, §5.1](https://web.gps.caltech.edu/~jackson/pdf/Tamama_JGR-Planets2025.pdf#page=10) used timing and relative amplitudes at those geophones to support a lander origin for several families with 4 and 10 Hz resonances. That evidence comes from another site.

At Hadley one could build waveform templates from the separate event types and test for weaker repetitions in held-out years. Detection efficiency would need testing by injecting templates at different amplitudes into both seasons. Locating a source would require independent local sensors resolving this band, ideally with travel times that distinguish a lander signal from nearby ground sources. The [second vertical channel](axes.md) cannot resolve most of this band. An electrical disturbance or a change in sensor sensitivity remains possible.

## Replay

[Code](event_mask.py) · [Results](event_mask.csv) · [Nightly readings and catalog counts](event_mask_nights.csv) · [Original band comparison](power_ratio.md)

Use the original six-hour SHZ files in `.raw` from the [midnight replay](README.md#reproduce) and [ten-band table](season_shape.md#replay). The script checks all 76 waveform hashes and all 760 original band powers. The catalog is [Onodera 2026, High frequency moonquake catalog v2](https://zenodo.org/records/25310670), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The nightly counts aggregate the original windows.

```sh
curl -fLsS https://zenodo.org/api/records/25310670/files/S15_New_MQ_SP_v2.csv/content -o .raw/S15_New_MQ_SP_v2.csv
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B event_mask.py --check
```

A padding value of −1 denotes the unmasked reference. At each other setting count catalog windows overlapping the nominal six hours after expanding each end. Exclude every ten-second block whose actual time span overlaps any expanded interval. Use half-open intervals throughout. Keep the [existing sampling and eight-count jump rules](spectrum.md). Recompute the spectrum with the surviving pairs at each lag. Require 1,080 surviving blocks per night for each comparison. Refit the original and masked values on those same dates.

Regress log band ratio on an intercept and the annual cosine peaking on February 1. Report 100 times the exponential of twice the slope minus 100. For the middle band alone report twice the slope in squared counts. Each night receives equal weight. The three exclusion widths share most of their data.
