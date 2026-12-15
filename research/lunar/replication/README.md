# A candidate A7 moonquake on 9 August 1975

**Follow-up.** The three-station August result survives removing the Apollo 12 vertical channel. The [four-station result depends on the Apollo 14 Y channel](flanks/README.md), which has a [mission-report caveat](prior/README.md). The match persists from minutes 20 to 29 but misses an additional leading-minute test. Across [36 earlier dates](transfer/README.md) and [36 dates near known events and their controls](transfer/neighbors/README.md), none of 212 further unlisted times passed the primary two-window rule.

**Four Apollo stations recorded a waveform consistent with another event from the known A7 deep moonquake cluster.** The best alignment starts at **14:49:15.5 UTC** on day 221. This timestamp places the reference on the record. The physical origin time is unknown. We found no entry within 30 minutes in the [13,057-event expanded Apollo catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm).

The strongest test used 25 previously unexamined days. We searched Apollo 15 and 16, fixed the [75 unlisted times](earlier/picks.csv) and then measured Apollo 12 and 14. We also tested a later part of the signal, the coda, with no adjustment to time or polarity. **Only the 9 August candidate passed both the two-window and four-station rules.** A known A7 event on day 249 also passed both in a separate check of cataloged times. [All scores](earlier/results.csv) include the misses.

![Early and late correlation scores at each Apollo station versus seconds from the August alignment](alignment.png)

| Station | Role | Early score at fixed time | Early score within ±0.25 s | Late score at fixed time |
| --- | --- | ---: | ---: | ---: |
| Apollo 15 | Set the time | 13.53 | 13.53 | 7.39 |
| Apollo 16 | Screen | 17.46 | 22.66 | 14.67 |
| Apollo 12 | Follow-up | 7.13 | 7.65 | 5.11 |
| Apollo 14 | Follow-up | 5.84 | 6.95 | 6.32 |

The scores measure distance from the median daily correlation in scaled median absolute deviations. They have no Gaussian significance interpretation. The Apollo 12 sum across the two windows exceeded all **78,799** valid time shifts. The early Apollo 12 and 14 sum exceeded all **81,594** shifts. The comparisons use overlapping records and the same candidate, so multiplying the two tail fractions would be unjustified.

## What could account for the match?

* **Another source.** The [source comparison](specificity/README.md) removes Apollo 14 and all four training events. Seven other usable A7 references outscored all 147 comparison references from 60 other groups. This supports a link to A7. The test reuses the candidate data and cannot locate the source.
* **A nearby entry.** The nearest expanded catalog time, [1975-221-1529](earlier/catalog.csv), is unclassified and starts 39 minutes 44.5 seconds later. Its strongest early screen score within two minutes was 3.28, below 4.5. We cannot exclude an erroneous catalog time or identify every event present in a long coda.
* **Instrument noise.** A [short-period catalog](https://doi.org/10.5281/zenodo.8373651) window on Apollo 14 spans 14:32–15:06. The [study](https://doi.org/10.1029/2023JE008153) labels its Type 0 class non-seismic, including mechanical noise. This overlap deserves attention. The two-window decision uses only Apollo 12, 15 and 16. No Apollo 15 or 16 entry overlaps the measured interval. The short-period catalog does not cover Apollo 12. The [cross-check](crosscheck.csv) uses calendar timestamps and an alternate day-of-year interpretation where the Apollo 15 fields disagree. It skips 15 undated Apollo 15 rows from 1977.
* **Bad telemetry or copied records.** The [raw audit](audit.csv) found no missing or 0/1023 rail samples in any of 11 components across either window on 9 August. All 18 comparisons to one same-mode A7 reference were positive using bandpassed counts without instrument correction or stacking. Apollo 14 had a different response and is excluded from that comparison. None of the 96 full 30-second vertical-channel snippets at stations 12, 15 and 16 [recurred byte for byte](duplicates.csv) on the other 56 study days at each station. This would miss copies outside the checked dates or with altered samples.

The evidence supports an **A7 repeat candidate absent from the expanded catalog**. We have no independent catalog designation or evidence for a new moonquake source. A [published classification study](https://doi.org/10.1002/2015JE004862) searched Apollo 16 data through June 1975. We cannot establish priority over all previous analyses or unpublished lists.

## How the tests evolved

The [earlier timing study](../README.md) tested A1. This search addresses A7, another cluster with 86 entries in the expanded catalog. A [2007 survey](https://doi.org/10.1029/2006JE002847) added events for other clusters. [Section 6.1 of the associated dissertation](https://escholarship.org/content/qt9dv7n459/qt9dv7n459.pdf#page=178) reports that A7 searches produced many spurious peaks. We chose to require waveform agreement at separate stations.

1. **Sensitivity.** The [first protocol](protocol.md) reserved eight [known A7 times](controls.csv). Six passed the early screen. Two had usable follow-up at both additional stations and both passed. The other six were limited by gaps, missing files or an unusable channel. Among 96 [other catalog starts](controls_catalog.csv), nine passed the screen. Four had a complete follow-up and [none passed](comparison.csv). The limited control coverage precludes a precise false-positive rate.
2. **Initial search.** The 20 dates covered [414.1 hours](search_coverage.csv) of usable paired screening time before catalog vetoes. None of [57 unlisted peaks](replication.csv) passed the four-station rule. Only 41 had complete time-shift comparisons. A separate [catalog check](coincidences.csv) found a strong four-station A7 match near 1975-331-0347, labeled as a meteoroid impact. A gap prevents the full coda check. An overlapping event and a misclassification remain possible.
3. **Exploratory follow-up.** We fixed a [late-coda test](coda-protocol.md) after viewing early scores. Three of the same 57 peaks passed on Apollo 12, 15 and 16. They are 1975-358 at 02:47:13, 1975-359 at 17:49:24 and 1976-020 at 12:34:47.125 UTC. The first two fell below the Apollo 14 early threshold and the third lacked an Apollo 14 record. Several horizontal channels hit the instrument rails. The [late scores](coda.csv) leave the original failures unchanged.
4. **Fresh test.** We fixed the [earlier-date protocol](earlier/protocol.md) before acquiring the next 25 days, extending the same 27.3-day grid back through 1975. The [570.8 hours](earlier/coverage.csv) of paired screening time yielded 75 unlisted peaks. Of these, 68 had both Apollo 12 time windows and 69 had the early paired comparison. Missing data count as failures. In addition to 9 August, a weaker peak on day 222 passed the four-station rule alone. Day 193 missed both despite a high screening score. [All catalog starts](earlier/catalog.csv) were assessed separately. The periodic spacing influenced which dates we searched, so it cannot independently validate these peaks.

## Measurement

Read the [NASA PDS continuous records](https://pds-geosciences.wustl.edu/missions/apollo/apollo_pse.htm), use the [ATT timing trace](https://doi.org/10.3847/PSJ/ac87af) to correct component times and interpolate to 8 Hz. Exclude windows with gaps greater than two seconds. Apply the velocity response correction with a trapezoidal 0.25, 0.45, 1.15, 1.5 Hz passband and clip filtered extremes at five robust daily scales. Average normalized correlations across MH1, MH2 and MHZ, using just the two horizontals on Apollo 14.

Align three grade A/B A7 events to 1976-184-0314 with a common delay and sign across stations. [Training lags](alignment.csv) range from −79 to −14.625 seconds. Stack unit-normalized channels separately for 120–600 s and 660–1,140 s after the anchor. Use the same training lags in both. The initial screening allowed either common sign and a 0.25 s tolerance on Apollo 16 relative to Apollo 15. Every candidate must be more than 30 minutes from every expanded catalog start and at least 30 minutes from other selections on the same UTC date.

The fresh two-window test requires early scores of at least 3 on Apollo 15 and 16 with a sum divided by √2 of at least 8. Apollo 12 must reach 4 at the fixed time. All three stations must reach 3 in the late window with the same sign and no time adjustment. The other test uses the original early screening threshold and requires both Apollo 12 and 14 to reach 2.5 within 0.25 seconds. Each comparison uses at least 10,000 valid whole-second shifts within the date, excluding ±1,200 seconds for the two-window sum and ±600 for the early pair. The plus-one exceedance fraction must be at most 0.05/75 for each test. Nonstationary noise could invalidate the time-shift comparison.

## Reproduce

From this directory, Python 3.12 alone can replay the decisions and check the locked files offline.

```sh
python3.12 -I check.py
```

For a complete waveform replay, use Python 3.12, uv and curl. The [initial](sha256.txt) and [earlier-date](earlier/sha256.txt) manifests pin 834 MiniSEED files and the station metadata, about 454 MiB in total. The catalog comparison adds three small CSV downloads. Raw files remain in the local `.raw` cache. The [source comparison](specificity/README.md) has its own instructions.

```sh
python3.12 -I fetch.py
uv run --python 3.12 run.py --check
uv run --python 3.12 compare.py --check
uv run --python 3.12 coda.py --check
uv run --python 3.12 earlier/run.py --check
uv run --python 3.12 audit.py --check
python3.12 catalog.py --check
uv run --python 3.12 figure.py
```
