# Can the two instruments recognize a known impact?

**A Saturn rocket stage gave us a way to check which vibrations both vertical sensors could pick up.** We measured how their readings lined up across frequencies after the Apollo 16 upper stage hit the Moon. The closest matches among 868 half-hours of lunar night came from two dates with cataloged meteoroid impacts. The next two matched deep moonquakes.

The test works best below 2 Hz. Even the rocket impacts did not give us a dependable comparison where most of the [annual change](power_ratio.md) appears. Whether ordinary ground movement explains that change remains open.

## A test with a known source

We used [NASA's Earth-received impact times](https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_impact.html) rounded to the nearest second. NASA estimates the Apollo 16 time to within about four seconds from seismic data. We compared the hour preceding each listed time with the following hour. This allows for the time the vibrations took to reach Apollo 15. It also mixes quiet periods and impact signals.

| Impact | 0.2–2 Hz before | After | After, shifted | Similarity to Apollo 16 after impact |
| --- | ---: | ---: | ---: | ---: |
| Apollo 16 upper stage, April 19, 1972 | 0.73% | 39.63% | 0.42% | 1 by definition |
| Apollo 17 upper stage, December 10, 1972 | 0.61% | 43.46% | 0.65% | 0.991 |
| Apollo 17 lunar module, December 15, 1972 | 0.39% | 18.89% | 0.61% | 0.974 |

The percentages are [mean squared coherence](coherence.md) between SHZ and MHZ. The similarity score also considers the relative timing at each frequency. It ranges from −1 for a reversed pattern to +1 for an exact match in shape. The Apollo 15 lunar module recording yielded zero usable blocks under the original eight-count jump limit. We kept it in the [control table](impact_controls.csv) with empty scores.

The short-period channel clearly picked up a change near 3 Hz. After the two upper-stage impacts its mean spectral power in the three bins at 3.00–3.21 Hz rose to 13.2 and 43.4 times the prior hour. On MHZ it rose to just 1.32 and 1.43 times the prior hour. Below 2 Hz the corresponding increases on MHZ were 35.0 and 39.7 times. These ratios use the mean squared magnitude of the windowed Fourier coefficients on retained blocks, without instrument correction. Leakage from other frequencies and the unequal rejection of high-amplitude intervals can affect them.

Across 2–3.3125 Hz, first-hour coherence for those three events was 0.32%, 0.55% and 0.41%, compared with 0.37%, 0.32% and 0.29% after shifting. Only three bins overlap the 3–8 Hz annual band. There the corresponding values were 0.39%, 0.07% and 0.29% versus 0.58%, 0.28% and 0.09%. Neither Apollo 17 event reproduced a strong, consistent match to the Apollo 16 timing in those bands. All three controls used peaked mode. We cannot infer a detection threshold for ground motion at night or in flat mode from this experiment.

## Looking for the same timing in lunar darkness

Divide the original 76 six-hour recordings into 912 fixed half-hours. Of these, 868 had at least 60 usable paired intervals. Rank by similarity in the lower band. The [expanded Apollo catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm) lists the following events near the four highest scores.

| Start of half-hour, UTC | Similarity | Catalog time, UTC | Updated catalog type |
| --- | ---: | --- | --- |
| December 3, 1975, 02:00 | 0.855 | 01:51 | Meteoroid impact |
| December 24, 1973, 10:00 | 0.847 | 10:05 | Meteoroid impact |
| October 22, 1976, 18:00 | 0.833 | 18:13 | Deep moonquake A6 |
| September 12, 1977, 16:00 | 0.815 | 16:03 | Deep moonquake A18 |

The [two best full nights](impact_nights.csv) also came from the two impact dates. On the first date, similarity rose from 0.192 in the 30 minutes before the catalog time to 0.877 in the next 30 minutes. On the second it rose from 0.074 to 0.898. [All four cataloged impact times marked visible on the Apollo 15 long-period vertical channel](impact_edges.csv) include a weaker match in 1971 and one event a minute before the recording ended.

All ten highest-ranked half-hours had a cataloged deep moonquake or meteoroid impact start in that half-hour or the preceding one. They correspond to eight distinct events. The count was 18 of 20 for the top twenty, 154 of 868 overall and 3 of 20 after the time shift. These are exploratory comparisons. We checked the catalog while developing the score and chose the time tolerance after inspecting matches. Adjacent intervals can share an event. The catalog draws on the same station network. We then fixed the scoring and matching rules. [Testing 175 different hours](impact_validation.md) gave 6 matches in 20.

The match recognizes a timing pattern shared by several kinds of ground motion. It cannot identify an impact by itself. On the 54 peaked-mode nights the similarity correlated +.243 with the February cosine, compared with −.164 on 22 flat-mode nights. Keeping the strength of the matching component gave +.133 and −.006. The mode also changes with mission year.

## Replay

Use the [paired native recordings](coherence.md#method-and-replay) and the [expanded catalog extract](../../../../../../events.csv). The [script](impact.py) downloads four additional three-hour station windows, about 3 MB, and verifies all input digests.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B impact.py --check
```

Use the same 512-slot and 64-slot blocks, missing-value checks, template subtraction, Hann window and five-block shift as the paired analysis. Compute the complex normalized cross-spectrum of the two channels. For bins 2 through 19 take the real part of its inner product with the conjugated Apollo 16 reference. Divide by the product of the vector norms to get similarity, or by the squared reference norm to get projection. Projection measures the matching component of normalized coherency, without units of physical amplitude. Refit the annual contrast to each signed score with an intercept and report twice the slope.

[Half-hour rankings and catalog times](impact_intervals.csv) · [Fits by mode](impact_fits.csv) · [Catalog definitions](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollo_seismic_event_catalog/data/levent.1008weber.xml)
