# Which Apollo 15 time goes with which label?

In the [High frequency moonquake catalog](https://doi.org/10.5281/zenodo.8373651), Apollo 15 has 10,075 numbered rows. The last 15 lack times. Of the 10,060 rows with times, **7,995 show two different dates**. The Start timestamp disagrees with the separate year and day-of-year fields. A reader looking up an event by date can get a different answer depending on the column they use.

The [proposed crosswalk](crosswalk.csv) keeps every time window intact. It uses two source identifiers, the row carrying the timestamps and the row carrying the proposed class. Of 8,944 pairs, 8,880 have different row numbers and **6,221 would have a different class**. We leave the other 1,116 timestamp pairs unresolved. These are candidate associations. The cause of the column disagreement remains unknown.

Two tests using Apollo 15 seismograms favor matching the lists by date and order. The second test compared signals from the same day. On 20 of 24 dates the signal with the stronger relative 4 Hz resonance was the one predicted by the proposed pairing.

## Does this happen at the other stations?

**No conflicts in 18,901 timed rows** in the other two files of this release. We compared the date part of Start with the date implied by YYYY and DOY. At Apollo 15 all 7,995 disagreements put the nominal date entirely outside the interval from Start through End. A window crossing midnight cannot explain them. The largest difference was ten days.

| Station | Rows with timestamps | Conflicting dates | Range of Start date minus nominal date |
| --- | ---: | ---: | ---: |
| Apollo 14 | 10,822 | 0 | 0 days |
| Apollo 15 | 10,060 | 7,995 | −1 to +10 days |
| Apollo 16 | 8,079 | 0 | 0 days |

[Station checks](station_dates.csv) · [Test using lengths alone](#can-window-lengths-predict-the-labels)

## Which version is affected?

This audit is specific to the [v1.0.0 distribution](https://doi.org/10.5281/zenodo.8373651) of 17 October 2023 and the exact file hash below. On 16 December 2026 the [DataCite parent](https://api.datacite.org/dois/10.5281/zenodo.8373650) listed this as its only version. We found no replacement in title or related-identifier searches. A fresh request to Zenodo was blocked, so the checks use the project copy downloaded earlier. A new copy should be matched to the published digest before applying these results.

The [correction preprint](https://doi.org/10.22541/essoar.176158428.82391909/v1) describes transcription from an incorrectly sorted table. The [journal erratum dated 9 February 2026](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2023JE008153) corrects Table 1, Table A1 columns 5 and 7–11, and Figure 19. It does not specify changes to the separate S15 catalog's date or class columns. We used the corrected Table A1. We cannot infer the cause of the S15 discrepancy from the erratum.

## Two lists in the same file

Both sequences of dates are sorted. Treat Start and End as one list and year, day-of-year and Type as another. For each calendar day with equal numbers of entries on both sides, pair the first entries, the second entries and so on. This uses no class values or waveforms. The proposed change depends on whether the two lists retain the same order within each day.

For any day with counts $n,m$, at most $\min(n,m)$ pairs can share that day. Both lists are sorted, so these bounds can be attained simultaneously, for a total of 9,994 same-day pairs. On days with $n=m$, a maximum order-preserving match forces every pair. On days with $n\ne m$, matching to either the first or the last $\min(n,m)$ entries of the longer list shows why there is no individually forced pair. Equal counts cannot exclude offsetting errors or swaps. Source rows that do not appear in the proposed-label column have not been deleted from the source.

## A check against reported shallow quakes

The [study defining the classes](https://doi.org/10.1029/2023JE008153) uses Type 7 for signals with two high-energy arrivals. We transcribed the [41 times in Table A1](table_a1.csv) with S15 listed first. All 19 Type 7 entries in the S15 catalog have a year and day-of-year corresponding to exactly one of those published starts. In the original rows, **zero of 19** timestamp windows contain that start.

After the date-rank rejoin, **14 of 18** assigned windows contain the published start. Four miss by 166, 236, 268 and 678 seconds. On 29 December 1973 there are 12 windows and 11 labels, so we left that entry unresolved. See [all distances in seconds](timing.csv). In this table `origin_utc` is the published Start time. It need not be the physical origin time of the quake. Windows and individual event times serve different purposes and can be offset. This comparison shares a source with the catalog, and we saw it before designing the waveform test.

## Checking the 4 Hz and 8 Hz signals

The [protocol](protocol.md) and [40 selected dates](sample.csv) were fixed at commit 9c25956 before checking their short-period traces. Type 2 events have a resonance near 4 Hz, Type 3 near 8 Hz. We selected windows where the two assignments give opposite predictions and measured the strongest 4 Hz and 8 Hz levels in each window relative to each band's daily median. Subtracting the 8 Hz level from the 4 Hz level gives a contrast in decibels.

**The rejoin passed this test.** On the [39 usable dates](validation.csv), Type 2 scored higher than Type 3 in **341 of 380 comparisons** (89.7%) using the proposed labels. Using the original rows gave 39 of 380 (10.3%). These two scores are complementary by construction. The protocol required at least 75% for a positive finding. The 1975 day 244 window had only seven usable ten-second frames out of 18 and failed coverage.

Median contrasts were −3.715 dB for proposed Type 2 and −11.584 dB for proposed Type 3. This compares relative band strengths. Both groups had stronger normalized peaks at 8 Hz by the median. Each of the 19 and 20 dates contributes to many comparisons, so the 380 comparisons are not independent. The fraction does not estimate the accuracy of all 6,221 label changes.

## Same-day test

The first comparison might reflect different thermal environments across days. We [registered another test](paired.md) at commit 5419bbf with [24 new dates](paired.csv). Each date has two separate windows where Types 1 and 2 would trade places. Type 1 has both resonances, so Type 2 should have a larger 4 Hz minus 8 Hz contrast within that date. Here there is just one comparison per day.

[All 24 pairs](contrast.csv) passed the coverage requirement. **20 of 24** (83.3%) favored the proposed order, above the 75% threshold. Subtracting the proposed Type 1 contrast from the proposed Type 2 contrast on each date gave a median difference of +6.650 dB. Four pairs favored the original order (1975 days 216 and 227, 1976 day 275, and 1977 day 015). This controls for differences between days. Conditions and other signals can still vary within a day.

### Post hoc checks on start order and duration

The proposed Type 2 window started later on 18 of the 24 days. We checked whether the result depended on the order or duration of the windows. The proposed order still won more often in both start orders and for both shorter and longer windows. These are exploratory breakdowns of the same 24 pairs. The small groups limit what can be inferred about either effect.

| Proposed Type 2 relative to Type 1 | Days favoring proposed order | Days compared |
| --- | ---: | ---: |
| Started earlier | 5 | 6 |
| Started later | 15 | 18 |
| Shorter window | 12 | 14 |
| Equal duration | 2 | 3 |
| Longer window | 6 | 7 |

## Can window lengths predict the labels?

**Inconclusive.** The two waveform tests focus on particular class disagreements. We wanted to check the proposal across a wider set. After inspecting the date counts and earlier tests, we [fixed a new test](duration.md) at [059f95e](https://github.com/grokagora/.github/commit/059f95e). It uses the length of the catalog window, which can reflect the analyst’s choices as well as the signal.

For Apollo 14 and 16 separately, we counted how often each class had a given window length. On each proposed change at Apollo 15 we asked which of the two classes more often had that length at the comparison station. The minimum training count excluded 37 of the 6,221 changes. We also compared each proposed daily order with all circular shifts of the same day's labels. This preserves daily class totals. We counted ties as half a win and gave each day equal weight.

| Training station | Proposed class favored | Proposed order vs shifts on 1,396 days |
| --- | ---: | ---: |
| Apollo 14 | 3,099 / 6,184 (50.1%) | 48.8% |
| Apollo 16 | 3,024 / 6,184 (48.9%) | 53.8% |

All four results fall between the 40% and 60% decision thresholds. Duration alone did not support either assignment. The waveform results cannot be extrapolated to all 6,221 changes.

[Results](duration.csv) · [Counts by class pair](duration_pairs.csv) · [Every day](duration_days.csv) · [Scoring code](duration.py)

## What changes on 28 May 1977?

For 100 consecutive timestamp rows, 9431 through 9530, the date agrees with the year and day-of-year 15 rows later. The table shows how the rows line up.

| UTC window | Start row | Label row | Original Type | Proposed Type |
| --- | ---: | ---: | ---: | ---: |
| 04:32–04:52 | 9452 | 9467 | 1 | 1 |
| 05:57–06:18 | 9453 | 9468 | 1 | 1 |
| 07:57–08:27 | 9454 | 9469 | 1 | 8 |

The candidate [A74 signal](../README.md) at 06:06:14.250 UTC still overlaps Type 1 activity in this interpretation. Taking the day-of-year from row 9467 and its same-row time of day would instead suggest 06:22–07:07 on 28 May. The calendar timestamp for that row is 31 May.

An exploratory [six-window comparison](may.csv) shows why the day cannot be inferred from loudness alone. For 05:57–06:18 the highest mean of the two band levels was 28.27 dB on 28 May and 31.79 dB on 26 May, the other date on row 9453. This comparison uses both levels from the same ten-second frame. It is separate from the 40-day test. These results cannot establish whether a thermal signal and a deep moonquake were both present.

## Reproduction and sources

Run from this directory. The offline check uses the standard library. The waveform replay downloads [S15 SHZ and ATT from NASA PDS](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/continuous_waveform/s15/) one day at a time and records file hashes.

~~~sh
python3.12 -IB check.py
python3.12 -I duration.py --check
uv run --python 3.12 spectra.py | diff -u validation.csv -
uv run --python 3.12 may.py | diff -u may.csv -
uv run --python 3.12 contrast.py | diff -u contrast.csv -
~~~

The SHA-256 of the uncompressed S15 file is `b960fb4e1f2e673f2ab1b75c5a6c423b038bc459c4148c302b1bce3c2b874dae`.

The [Apollo 14](sp14.csv.gz), [Apollo 15](sp15.csv.gz) and [Apollo 16](sp16.csv.gz) files decompress to the original S14_New_MQ_SP.csv, S15_New_MQ_SP.csv and S16_New_MQ_SP.csv bytes from the [original Zenodo release and author credits](https://doi.org/10.5281/zenodo.8373651), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [crosswalk](crosswalk.csv) is our derived interpretation. IDs refer to the original release. [audit.py](audit.py) rebuilds the two alignment tables and verifies the source digest. The table of published starts is a transcription of numerical facts from [Appendix A, Table A1](https://doi.org/10.1029/2023JE008153).
