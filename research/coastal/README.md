# Can two gauges outperform one?

**A second gauge helped against Atlantic City alone but lost to Cape May alone.** We tested whether combining the two could pick the times of strong, rapid water-level deviations at a third site, Lewes. We would keep Cape May as the simpler baseline for this location.

| Test | Paired selections | Atlantic City | Cape May | Strongest shifted comparison |
| --- | ---: | ---: | ---: | ---: |
| First six Junes, 2020–25 | 62.75 mm | 48.08 mm | — | 35.50 mm |
| Earlier six Junes, 2014–19 | 112.50 mm | 41.67 mm | 142.25 mm | — |

Each cell is the mean of six Lewes peaks, one per June. A peak measures how far a reading deviates from interpolation between the observations 18 minutes before and after it. These figures measure short-term variation, not wave height. The [protocol](protocol.md) gives the selection rules and the order in which we chose them.

## What changed our conclusion?

- **Positive control.** The [known June 13, 2013 event](https://nctr.pmel.noaa.gov/eastcoast20130613/) ranked first at Atlantic City at 18:42 UTC. The pair ranked June 13 second. Its first choice was 03:42 UTC on June 14. We scored the date as specified, even though oscillations may cross midnight.
- **Initial sample.** The pair beat the single site and all 29 day shifts. June 16, 2022 accounted for 69 of the 88 mm cumulative advantage. At Lewes the deviation reached 126 mm at 16:18 UTC. The single-site rule selected a different day with 57 mm.
- **Replication.** We added a comparison with Cape May, across the bay from Lewes. The pair beat Atlantic City in five of six Junes. Against Cape May it won once, tied four times and lost once. In June 2019 Cape May found a 238.5 mm deviation at Lewes, while the pair picked a different day with 57.5 mm. The rule failed the [replication criterion](protocol.md#replication-rule).

We did not identify a new meteotsunami. Such a claim would need independent evidence of the cause, including weather and pressure data. A [NOAA study of 125 stations](https://repository.library.noaa.gov/view/noaa/50029) provides a stronger reference for event classification.

## Data quality and reproduction

[NOAA CO-OPS](https://api.tidesandcurrents.noaa.gov/api/prod/) supplied 2013–25 June water levels at Atlantic City (8534720), Cape May (8536110) and Lewes (8557380). This local [extract](levels.csv) converts mean-sea-level readings to integer millimetres. Each June has 7,200 slots numbered from zero in six-minute intervals starting at midnight UTC on June 1. We kept 275,765 of 280,800 possible observations. Blanks indicate missing, unverified or [flagged values](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html). Cape May lost 2,263 readings in June 2022 and 1,581 in June 2023. A flag can exclude a real extreme. The results describe only the retained data.

Both methods required a usable reading at the other selection site within an hour. This excluded all of June 7, 2022. Dropping that requirement for Atlantic City alone left every monthly winner unchanged. A comparison window at Lewes could be partial. All winning windows had observations. The [daily table](daily.csv) gives every eligible daily winner in descending order within each month and method. The Cape May baseline anchors time at Cape May. The other methods anchor at Atlantic City.

From the repository root, `python3.12 -I research/coastal/run.py --check` recomputes all 958 daily rows offline and checks them against the table. To rebuild the inputs run `python3.12 -B research/coastal/fetch.py` and inspect the differences before regenerating the table. This makes 39 public API requests and replaces the local extract. The code uses the Python standard library.
