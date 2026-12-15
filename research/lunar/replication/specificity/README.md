# Which source best matches the 9 August signal?

**The seven highest correlations all came from A7.** We left out Apollo 14 because a short-period noise warning overlapped the signal. We also left out the four records that supplied the search template. That left individual recordings from three stations for testing which source best matched the [candidate](../README.md).

The [comparison rule](protocol.md) was fixed after selecting this candidate and before ranking the reference library. We required two A7 matches above every other group, with positive correlations in both time windows for each match. All seven usable A7 recordings satisfied that rule. The best recording from another group, A74, scored 0.06831. There were 147 usable records from 60 other groups, including 18 from A1. Gaps or missing data excluded 24 of 178 records.

| Reference in the expanded catalog | Early | Late | Mean |
| --- | ---: | ---: | ---: |
| 1976-102-1251 | 0.281 | 0.190 | 0.235 |
| 1976-130-1544 | 0.246 | 0.168 | 0.207 |
| 1975-249-1550 | 0.271 | 0.140 | 0.206 |
| 1976-294-0233 | 0.254 | 0.152 | 0.203 |
| 1976-073-1320 | 0.227 | 0.157 | 0.192 |
| 1977-091-1507 | 0.158 | 0.091 | 0.125 |
| 1976-234-0537 | 0.106 | 0.058 | 0.082 |

We used 14:49:15.5 UTC on 9 August 1975 as the alignment reference. For each cataloged record, the algorithm searches within two minutes of its catalog time. One time offset and one sign must serve all nine components at Apollo 12, 15 and 16 in both eight-minute windows. The [full scores](scores.csv) include omitted comparisons. The best A7 mean at the later 15:29 catalog start was 0.03321, below the best alternative at 0.04532. The 13:04 comparison lacked complete coverage.

This follow-up reuses the candidate, pre-processing and dates. The ranking supports an A7 association. It cannot determine the physical origin time, locate the source or supply a survey-wide error probability. Source groups have unequal representation and signal strength.

Run `python3.12 -I check.py` here for the offline check. Once the parent study has populated its waveform cache, `uv run run.py --check` recomputes the table from the station records.
