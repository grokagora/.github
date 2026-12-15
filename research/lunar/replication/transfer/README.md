# Does the A7 pattern extend back into 1974?

**No unlisted repeat passed either rule.** We checked six earlier cycles, each with a three-day target window and three comparison days one week later. The 108 [frozen selections](picks.csv) include three unlisted peaks per day in both arms. Every one missed the required early score of 8. The strongest scores were 6.11 on the target dates and 5.62 on the comparison dates. No cycle had a qualifying event in either arm. There is no evidence for a phase preference from this test.

| Calendar | Dates | Paired screening hours | Unlisted selections | Valid two-window comparisons | Valid four-station comparisons |
| --- | ---: | ---: | ---: | ---: | ---: |
| Target | 18 | 386.73 | 54 | 46 | 49 |
| One week later | 18 | 383.88 | 54 | 49 | 22 |

The [protocol](protocol.md) fixes the dates, screen, two-window criterion, separate four-station diagnostic and source comparison. We used the [original templates](../README.md) unchanged and held back Apollo 12 and 14 until the screening selections were frozen. Each time-shift comparison required at least 10,000 valid shifts and a plus-one exceedance fraction no greater than 0.05/108. Missing data count as failures. Gaps and uneven coverage, especially in the four-station comparison, limit sensitivity. The [coverage](coverage.csv), [separate catalog screen](catalog.csv) and [full follow-up](scores.csv) retain those limitations. The paired sign test has zero discordant pairs and is uninformative.

## Did the search recover known events?

The templates use Apollo 15 and 16 in instrument mode 01. Both stations used mode 00 on these 39 days. The pipeline applies the appropriate instrument response. We searched three additional days with known A7 events that had helped us choose the grid offset. Their waveforms were untouched when we fixed the rules.

| Known A7 start | Early score | Four stations | Two windows |
| --- | ---: | --- | --- |
| 1975-058-0321 | 26.00 | Pass | Fail |
| 1975-085-2207 | 4.30 | Screen failed | Screen failed |
| 1975-113-0800 | 39.67 | Pass | Pass |

The first event fell short of the required 3.0 in the Apollo 12 coda at 2.48. The third passed the [source check](sources.csv). All seven usable A7 comparison records scored higher than all 147 alternatives. The weakest of the seven scored 0.213 against a maximum of 0.083 for the alternatives. Recovery of only one of three known events by the complete rule is a reason to avoid inferring that the cluster was silent.

## Reproduce

From this directory, run `python3.12 -I check.py` for offline decision checks. To replay raw waveforms, first follow the [parent instructions](../README.md) for its input records and alignment table. Then run the following commands with Python 3.12, curl and uv.

```sh
python3.12 acquire.py
uv run --python 3.12 transfer.py --check
```

The [screen](screen.sha256) and [follow-up](followup.sha256) manifests pin 78 daily MiniSEED responses, about 319 MiB. The [Apollo network archive](https://doi.org/10.7914/SN/XA_1969) distributes records from the [passive seismic experiment](https://doi.org/10.1126/science.167.3918.455) with the [restored timing trace](https://doi.org/10.3847/PSJ/ac87af). We used the public FDSN dataselect service, dropping ten seconds at each UTC boundary to exclude adjacent-day fragments. The common interiors of all eight screening traces on 1974-258 agreed sample for sample with the PDS copies. The two archives share the same underlying telemetry.

The [2015 Apollo 16 study](https://doi.org/10.1002/2015JE004862) also covered this period. We could not retrieve its supplemental event spreadsheets. Unlisted here refers only to the [expanded Apollo catalog](https://pds-geosciences.wustl.edu/missions/apollo/seismic_event_catalog.htm).
