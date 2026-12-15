# Does the Apollo 12 waveform support an A1 match?

**Leave 1977-147-1843 unclassified.** Its similarity to the proposed A1 reference was 0.0824, close to the median of 0.0813 for unrelated events. Six of 16 unrelated events matched the reference at least as well. The [timing screen](../README.md) justified checking the waveform, but this comparison gives little reason to prioritize an A1 link.

## What we measured

The original reference, 1975-276-0623, had a flat instrument response. The candidate had a peaked response. We also checked the nearest 1977 grade A and grade B A1 events by day of year with all three Apollo 12 components marked visible. The grade B reference used the candidate's instrument mode.

| A1 reference | Grade | Mode | Candidate score | Unrelated events scoring at least as high | Control AUC |
| --- | --- | --- | ---: | ---: | ---: |
| 1975-276-0623 | A | Flat | 0.0824 | 6 / 16 | 0.7891 |
| 1977-067-0200 | A | Flat | 0.0705 | 16 / 16 | 0.7031 |
| 1977-149-1136 | B | Peaked | 0.0959 | 8 / 16 | 0.6484 |

We selected the nine closest eligible 1977 events by day of year in each of three groups, breaking ties by catalog key. All controls had grade C and all three Apollo 12 long-period components marked visible, like the candidate. A gap longer than two seconds excluded one event per group. Eight A1 events, eight other deep moonquakes and eight meteoroid impacts remained. AUC measures the fraction of A1 versus unrelated pairs ordered correctly, with half credit for ties. Those 128 comparisons reuse the same 24 events.

The original reference gave signed correlations of 0.0966, 0.0484 and 0.1022 on MH1, MH2 and MHZ at a shared lag of +37 seconds. A positive lag samples the candidate later relative to its catalog time. [All scores](scores.csv) include controls and excluded rows with blank scores. The mode column describes the event being compared.

## How to check it

[Run the analysis](run.py) with Python 3.12, uv and curl from this directory.

```sh
uv run --python 3.12 run.py --check
```

The first run downloads about 53.5 MiB from the [NASA PDS Apollo passive seismic archive](https://pds-geosciences.wustl.edu/missions/apollo/apollo_pse.htm). The [checksums](sha256.txt) pin 25 days of station XA.S12 MiniSEED for MH1, MH2, MHZ and ATT plus the [station responses](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-apollo_pse/data/xa/metadata/stationxml.xa.0.sxml). Raw traces stay in the local `.raw` cache. Use `--cache` to choose another directory. Omit `--check` to regenerate the scores.

1. Use [catalog times](../events.csv) and read from 150 seconds before to 750 seconds after each start. Linearly interpolate gaps of at most two seconds. Correct nominal sample times using the ATT clock trace, preserving component offsets as described in the [archive paper](https://doi.org/10.3847/PSJ/ac87af).
2. Remove each instrument response to velocity with a four-corner prefilter at 0.3, 0.5, 1.5 and 2 Hz. Interpolate onto an 8 Hz grid from −90 to +570 seconds, subtract the median and limit extremes to five scaled median absolute deviations.
3. Join the reference windows 0–120 and 300–480 seconds. Both horizontal reference channels reached zero counts around 147 seconds. We chose the windows after inspecting the traces to omit that excursion and its recovery.
4. Slide both windows together over ±90 seconds in 0.125-second steps. Compute Pearson correlation separately for each channel and take the largest absolute mean across lags. This allows a common polarity reversal and a common time shift.

This exploratory test uses one station and weak signals. Maximizing over 1,441 lags can raise scores by chance, which is why every control undergoes the same search. Timing errors, mode changes and clipping can hide a genuine match. The score is a comparison statistic and cannot establish or exclude a source location.
