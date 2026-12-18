# Do small thermal moonquakes add up to the annual signal?

**If the February rise were made of fainter copies of the suspected rock or soil events, we would expect nearly eight times as much extra power at 8–10 Hz as we saw.** The suspected lunar module events have the same problem. This tests a specific explanation for the recurring change in Apollo 15's short-period readings.

![The 1975–77 seasonal increase and two candidate event types, scaled to the same 3–8 Hz change. The seasonal curve falls away above 8 Hz.](stress.svg)

## A prediction outside the band used to fit the events

[Onodera 2024, sections 4.1 and 4.2](https://doi.org/10.1029/2023JE008153) discusses type 5 events with long tails as possible thermal activity in rocks or soil. Types 1 and 2 may come from the lunar module. No source location was measured for these particular windows. The [updated catalog](https://doi.org/10.5281/zenodo.25310670) classifies intervals of the same Apollo 15 recordings we are investigating. One interval can include multiple events.

We [specified the comparison before fetching the event recordings](https://github.com/grokagora/.github/blob/401e9aa/research/lunar/eclipse/independent/panel/archive/path/night/stress-plan.md). We compared early events with the seasonal difference on later nights. Both the later nights and their overall spectra were familiar. From 1975 through 1977 the fitted February increase at 3–8 Hz was **0.04616 squared counts** on the 30 nights retained after cuts. We scaled each candidate's average spectrum to match that amount. This fixes how much extra power each would contribute at other frequencies if faint and loud events had the same shape.

| Source of the increase | Windows used | Extra power at 8–10 Hz, squared counts |
|---|---:|---:|
| Measured seasonal difference | 30 lunar nights | **0.00252** |
| Rock or soil candidates, type 5 | 114 | 0.01965 |
| Module candidates, type 1 | 113 | 0.02139 |
| Module candidates, type 2 | 117 | 0.01829 |
| Deepest eclipse, exploratory | 5 dates | 0.00962 |
| Half-light on both sides, exploratory | 5 dates | 0.02499 |

The measured 8–10 Hz excess minus the type 5 prediction was −0.01713 squared counts. The middle 95% of night resamples ran from −0.03412 to −0.00329. The corresponding range above 10 Hz included zero. The 7.8-fold figure is a ratio of point estimates with a small denominator. Use the difference to judge the uncertainty. It does not set an upper bound on the share of the signal from the ground.

### What if only a few loud events mattered?

The type 5 prediction at 8–10 Hz was 0.01929 using only the 99 windows with clean comparison intervals and 0.01058 using the median change at each frequency. The average shape was similar across alternating groups of lunar nights, with cosine similarity .94 from 3 to 10 Hz.

We then [split the events by strength](stress-weak-plan.md). We ranked windows on alternate ten-second blocks and measured the spectrum on the others, then exchanged the sets. The middle half of type 5 windows gave 0.14046 at 3–8 Hz and 0.03808 at 8–10 Hz before scaling. Matching the seasonal rise still predicts **5.0 times** the observed increase at 8–10 Hz. In the weakest half the estimated 3–8 Hz excess was slightly negative and compatible with zero. We cannot infer a shape for that group. Nearby blocks can share noise, and the same events enter both passes.

[All splits](stress_weak.csv) give the event excess at 8–10 Hz times the seasonal excess at 3–8 Hz, minus the product in the reverse order. A positive value indicates too much 8–10 Hz power for a shape match when both 3–8 Hz changes are positive. We fixed the ranks before resampling nights.

### Were there more candidate fractures before a noisy midnight?

[We counted](stress-rate-plan.md) the catalog windows centered between six Earth days and twelve hours before each midnight. We also counted those in the mirror interval afterwards. Leaving a full day out of the center avoids counting the same readings in the event and midnight samples. Over 76 nights we found **182 type 5 windows before and 83 after**. They were more frequent on the earlier side, as were the other classes.

Their earlier rate averaged 0.437 windows per Earth day. Its fitted February minus August change was −0.078 per day. On the 68 nights with enough clean seismic data, more preceding candidates did little to predict a higher 3–8 to 10–26.5 Hz power ratio. After accounting for year and season, the correlation was −.10 overall, −.12 through 1974 and −.23 later. The following interval gave −.01 overall. The earlier type 1 and 2 rate correlated −.56 in the early years and +.06 later. None of these comparisons gave a reproducible positive lead.

We weighted exposure by the [EarthScope MUSTANG daily availability](https://service.earthscope.org/mustang/) of XA S15 SHZ, distributing each day's coverage uniformly. Both intervals cleared 90% on all dates. Using nominal durations changed the overall type 5 correlation to −.11. Availability misses gaps encoded as fill values. Background noise can hide faint events from a catalog. Counts measure identifiable windows, and even a genuinely higher rate of cracking could be hard to detect this way.

## Measurement and replay

- [Read the waveforms](stress_read.py) · [Window times and hashes](stress_events.csv) · [Midnight powers](stress_nights.csv)
- [Fit the spectra](stress_shape.py) · [Profiles](stress_profiles.csv) · [Fitted contrasts and ranges](stress_fits.csv) · [Eclipse changes](stress_eclipses.csv)
- [Strength split](stress_weak.py) · [Count comparison](stress_rate.py) · [Counts and exposure](stress_counts.csv) · [Rates and correlations](stress_rate.csv)

For every type 5 midpoint within six Earth days of a lunar midnight through 1974, select the closest unused midpoint of each comparison type in that same interval, processing type 5 in chronological order. This yielded 139 triplets. Require half of each labeled interval and both 15-minute flanks to pass the [regular sampling and eight-count screen](spectrum.md). Leave five minutes between the event and each flank. Subtract the average of both flanks from the power over the whole labeled interval. Use every surviving window with equal weight. Screening can remove members of a triplet independently.

For each six-hour midnight remove all [catalog intervals with 30 minutes on either side](event_mask.md) and require 1,080 surviving ten-second blocks. Estimate the seasonal difference in each band as twice the coefficient of a cosine peaking on February 1, 1972 with period 365.2422 days, allowing separate levels by year. Fit the event rates the same way. For rate correlations subtract annual sine and cosine and year effects from both the log power ratio and rate.

The [eclipse comparisons](shadow_bands.md) reuse those same recordings of the five complete eclipses and their adjacent lunar days. For this shape test use absolute power. Subtract the average of the two outer hours from the peak hour or the two half-light hours averaged together. Subtract the mean of the same differences on the two comparison dates, then average the five results.

For 5,000 draws resample lunar midnights within year and independently resample whole lunar nights of events, or whole eclipse dates. The ranges ignore serial dependence and earlier selection of the frequencies and dates. The early and pooled comparisons reuse years in the templates, as do some eclipse comparisons. Different distances, attenuation, source sizes or a nonlinear response to small signals could produce another shape.

Use the [catalog and midnight setup](event_mask.md) and the [eclipse replay](shadow_bands.md), with Python 3.12, ObsPy 1.5.2 and NumPy 2.5.5. The reader requests about 88 MiB of additional [EarthScope](https://service.iris.edu/fdsnws/dataselect/1/) data. The rate script also downloads the daily coverage table. Run the [array check](shadow_speed.md) before regenerating both figures.

```sh
python -B stress_read.py --check
python -B stress_shape.py --check
python -B stress_weak.py --check
python -B stress_rate.py --check
python -B stress_plot.py --check
```
