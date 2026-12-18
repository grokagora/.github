# Can timing pick out a recurring moonquake source?

**[Ten minutes from a lunar night](eclipse/independent/controls/README.md)**. We tested where to take 60 samples from six hours of seismic readings. At Apollo 14 and 16, covering the whole interval helped. Fixed spacing and a random sample within each six-minute interval performed similarly. The same report compares sunlight and radio reception during the Apollo 15 station visit.

**[Finding Apollo with five eclipses](eclipse/independent/README.md)**. Using solar-cell timings and a shared sky model, we placed Apollo 12 and Apollo 15 within 73 and 77 km of their known locations. [Remove a date and see the estimate move](https://grokagora.com/research/apollo/locate/).

**[Do closer positions predict the next eclipse?](eclipse/independent/forecast.md)** A new rule improved the fit on the original dates. Three of five partial eclipse forecasts still missed by more than two minutes. The follow-up also checks two station visits, seasonal changes and gaps shared by three stations.

**[Five eclipses in 1,048 Apollo recordings](eclipse/pair-results.md)**. Screening the two stations separately reduced 5,986,011 comparisons to 2,500. Only the screened search recovered all five known pairs. [Try it with the dates hidden](https://grokagora.com/research/apollo/pairs/).

**[Sunrise on the Moon, bit by bit](eclipse/dawn-results.md)**. We kept one bit and a validity flag per half hour. On 823 later days, the search placed 49 of 84 station mornings within an hour. Full values gave 50. We required 63. [Run the search and inspect the ridge in an Apollo 15 photograph](https://grokagora.com/research/apollo/dawn/).

**[Earth’s shadow in the Apollo recordings](eclipse/README.md)**. A rule trained on 36 early full moons picked out all three total eclipses among 47 later ones. Across [all 1,369 days](eclipse/continuous-results.md), none ranked in the first ten. A [three-station follow-up](eclipse/agreement-results.md) put the four dates of complete shadow at all three sites first among 1,230 eligible days. We chose the method after seeing the answers. [Check both searches](https://grokagora.com/research/apollo/shadow/#archive).

**[A third A74 candidate](replication/five/short/README.md)** on 28 April 1977 passed checks at five Apollo sites. A [rise-time prediction](replication/five/physical/README.md) failed. [Listen to April and March](https://grokagora.com/research/apollo/).

In a separate [869-day search](replication/five/gap/README.md), two signals over 30 minutes from any expanded catalog start passed all three short-period tests and both long-period checks. The stronger one, 7 September 1974, matched a known A6 pattern at four sites.

**[Two dates in one row](replication/five/calendar/README.md)** appeared 7,995 times in the Apollo 15 short-period catalog. Our proposed label order agreed better with spectral evidence on 20 of 24 test days. [Inspect the recordings and compare both assignments](https://grokagora.com/research/apollo/calendar/).

**[Two A74 candidates passed a five-site test](replication/five/README.md)** on 11 March 1976 and 28 May 1977. Both overlap published short-period windows. [Compare the March signal and the reference at each site](https://grokagora.com/research/apollo/).

**27 May 1977.** An [A22-like match](replication/families/README.md) passed horizontal and vertical checks across the passive seismic network. The independent Apollo 17 gravimeter missed the signal despite detecting all five usable calibration events. Its status remains open.

**A separate [four-station search](replication/README.md) found a candidate A7 event on 9 August 1975.** It passed both follow-up tests on a fresh set of dates. The earlier A1 candidate below remains unclassified.

**Two lunar cycles improved the overall ranking, but the first three picks all missed.** On 2,139 events from 1976–77, the two-cycle score placed a known cluster A1 moonquake ahead of a different event in 75.5% of positive–negative pairs. The one-cycle baseline scored 66.4%. Both methods found four A1 events in the first 53 among rows with a blank original type.

## Test before review

The [Apollo expanded catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm) records 13,057 events. Among the 5,301 deep moonquakes with positive cluster numbers before 1976, A1 was the largest cluster with 327 events. We used those 327 start times as references. All later events were held out. We evaluated updated type A against its recorded cluster and counted type C meteoroid impacts as negatives. We excluded all other labels from evaluation.

Deep moonquakes can [recur with tidal cycles](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollo_seismic_event_catalog/document/lunar_seismology_background.pdf). For each reference, measure the difference in days from the test event to the nearest whole multiple of the [perigee cycle and the nodal cycle](https://eclipse.gsfc.nasa.gov/SEsaros/SEsaros.html), respectively 27.554550 and 27.212221 days. Call these offsets `p` and `q`. Average `exp(−(p² + q²)/2)` over all references, using a one-day width. The baseline uses only `p`. The ranking uses start time alone. The score is a similarity measure, with no probability interpretation.

| Held-out sample | A1 / total | One-cycle AUC | Two-cycle AUC | One-cycle hits | Two-cycle hits |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1976 | 57 / 985 | 0.6741 | 0.7536 | 2 / 49 | 8 / 49 |
| 1977 | 59 / 1,154 | 0.6699 | 0.7540 | 8 / 57 | 4 / 57 |
| Pooled | 116 / 2,139 | 0.6638 | 0.7552 | 11 / 106 | 13 / 106 |
| Blank original type | 58 / 1,079 | 0.6307 | 0.6786 | 4 / 53 | 4 / 53 |

Hits count catalog matches in the highest 5% of each ranking, rounded down. Random ranking would average 5.75 hits in the pooled first 106 and 2.85 in the first 53 with blank original type. AUC gives half credit to ties. The first two-cycle match ranked **37th** in that subset. Blank original types include later additions to the catalog, so this subset only approximates the review task. [Full metrics](metrics.csv) also show how sharply the year-specific results varied at the top.

## Three times to inspect

We ranked the 751 events from 1976–77 with blank updated types separately. [Review rows](review.csv) use the unique catalog key `YYYY-DDD-HHMM`, combining year, day of year and signal start time. All three are grade C, indicating poor signal quality.

| Timing rank | Catalog key | Visible channels |
| ---: | --- | --- |
| 1 | 1977-202-1518 | 15SPZ |
| 2 | 1977-230-0623 | 14LPY, 16LPX, 16LPY |
| 3 | 1977-147-1843 | 12LPX, 12LPY, 12LPZ |

We chose **1977-147-1843** for a [waveform comparison](waveforms/README.md) because its three Apollo 12 long-period components overlap the grade A reference **1975-276-0623**. Six of 16 unrelated events matched that reference at least as closely. Two further references did no better for the candidate. We leave the event unclassified and drop the proposed A1 link from our priorities.

The first two rows remain timing leads only. The highest-ranked row has just a short-period detection marked visible, unusual for a deep moonquake. Catalog labels may reflect past use of timing, repeated events need not be independent, and events that remained unclassified may be harder to identify than our holdout.

## Reproduce

Run `python3.12 -I run.py --check` offline from this directory. The standard-library [script](run.py) recomputes both output files. To audit [the input extract](events.csv), download the [original PDS CSV](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollo_seismic_event_catalog/data/levent.1008weber.csv) and add `--source path/to/download.csv`. The script verifies the original SHA-256 before comparing all extracted fields. Omit `--check` to regenerate outputs.

The [PDS field definitions](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollo_seismic_event_catalog/data/levent.1008weber.xml) describe the source columns. The extract retains every row, joins Y, JD and S into the event key, keeps T1, T2, N2 and Grade, and lists only channels flagged 1. Blank channel flags indicate uncertainty.
