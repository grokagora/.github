# Did A7 repeat within the next two dates?

**No unlisted time passed the required two-window rule.** One lead on 1 November 1975 passed the separate early four-station diagnostic. A dead channel, an overlapping short-period event and weak follow-up at Apollo 12 make this a lead for review. The evidence falls short of a replication.

We tested all nine grade A or B A7 entries after the [August candidate](../../README.md), excluding the four training events. For each, the target dates were the next two UTC dates. The comparisons were those same dates shifted one week later. All 36 dates were new. [Schedule](schedule.py) · [Frozen test](protocol.md) · [Selections](picks.csv) · [Scores](scores.csv)

| Sample | Dates | Paired hours before catalog vetoes | Unlisted selections | Valid two-window comparisons | Valid four-station comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Target | 18 | 389.82 | 53 | 46 | 32 |
| Seven days later | 18 | 359.92 | 51 | 47 | 23 |

We retained the [previous transfer thresholds](../protocol.md), including 0.05/108 for each time-shift comparison despite selecting only 104 unlisted times. No cycle had a qualifying event in either arm, so there is no evidence for a preference between the two intervals. [Coverage](coverage.csv) differed between groups. The control date 1977-235 had no usable joint screen. [Catalog starts](catalog.csv) were more common on target dates and removed time from the search. These limitations preclude interpreting a miss as a quiet interval.

Three [known A7 times](picks.csv) were held out for sensitivity. The 1975-274 entry missed the 4.5 screening threshold at 4.08. Both 1975-303 and 1976-048 passed the two-window rule and the [reference comparison](sources.csv). Apollo 14 was unavailable for 1976-048. Both screening stations used the training mode 01 on 35 of 39 dates. They used 00 for all four dates in the final pair around 1977-226. We applied the original response correction throughout.

## What happened on 1 November?

The strongest unlisted signal aligned at **00:10:46.25 UTC on 1975-305**, a template placement with no claim about origin time. The nearest expanded catalog entry was 62 minutes 46.25 seconds earlier. The two early screening scores were 9.71 at Apollo 15 and 19.37 at Apollo 16, combining to 20.57. The next highest unlisted score was 6.81.

* The early Apollo 12 and 14 sum was met or exceeded at 26 of 82,348 comparison shifts, a plus-one fraction of 0.000328. This passes the four-station diagnostic. The [component analysis](components.csv) shows that the Apollo 14 match rests on one horizontal channel. MH2 scored 8.25 early and 5.72 late. MH1 scored −0.28 and −0.16.
* Apollo 12 reached only 3.28 early and 1.67 late against required floors of 4 and 3. The two-window sum had 92 equal or higher values among 79,189 valid shifts, a plus-one fraction of 0.001174. The raw vertical sensor was flat at 490 counts in the measured interval. Dropping that sensor gave 3.77 and 1.92. Keeping just MH2 gave 2.52 and 1.70. These checks do not change the failure.
* The [raw audit](audit.csv) shows a short shared telemetry gap during the late window. No selected component hit the 0 or 1023 rails. The flat Apollo 12 vertical has no meaningful single-channel correlation. Across four stations, none of 124 complete, varying 30-second MH2 snippets [matched exactly](duplicates.csv) on other available days of this study.
* A separate [short-period catalog](https://doi.org/10.5281/zenodo.8373651) [flags two overlaps](overlaps.csv). Apollo 14 entry 7329 spans 00:00–00:15, Type 0. Apollo 16 entry 4951 spans 00:17–00:53, Type 1. The [catalog study](https://doi.org/10.1029/2023JE008153) associates Type 0 with non-seismic noise and Type 1 with lunar-module thermal seismicity. The times describe analysis windows and can contain more than one signal.
* We inspected the separate Apollo 16 SHZ channel. The [minute spectra](power.csv) show strong power near 4 and 8 Hz around 00:28–00:31 and a smaller burst around 00:24. Removing 00:23:40–00:26:20 and the portion after 00:27:40 leaves 193.75 seconds of the late 480-second interval. The two horizontal correlations with the A7 template were [0.234 and 0.319](masked.csv), compared with 0.233 and 0.325 originally. This sensitivity check uses a mask chosen after viewing the short-period data.
* In an [exploratory source comparison](comparison.csv) excluding Apollo 14 and the flat Apollo 12 vertical, all seven A7 references outscored the 147 usable alternatives. Six of seven still did so when we also removed Apollo 16. The same six-of-seven count held using Apollo 15 alone. These comparisons reuse the selected data. They cannot rule out multiple sources in the same interval.

## Reproduce

Run `python3.12 -I verify.py` offline to check the locked files and replay decisions. For waveform replay, first follow the [original study instructions](../../README.md) to cache its input data, station metadata and short-period lists. From this directory use Python 3.12, uv and curl.

```sh
python3.12 fetch_days.py
uv run --python 3.12 survey.py --check
uv run --python 3.12 sensitivity.py --check
uv run --python 3.12 overlaps.py --check
uv run --python 3.12 short_period.py --check
```

The [screen](screen.sha256) and [follow-up](followup.sha256) manifests cover about 307 MiB of [Apollo network data](https://doi.org/10.7914/SN/XA_1969) in 78 daily responses. We reused the [transfer analysis](../transfer.py) and its treatment of UTC boundaries. The [short-period script](short_period.py) separately verifies the 70-minute SHZ extract, applies the ATT clock, interpolates missing samples, and sums Welch power in 1 Hz bands per minute. Those spectra are descriptive only.
