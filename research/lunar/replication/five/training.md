# Template calibration for five-station predictions

Use only cataloged records to build templates. The search dates and test thresholds will be fixed separately before any new search. The [previous A22 check](../families/README.md) already tested five training exemplars at S17. Train A6, A7 and A74 on the entries below. Use the existing five A22 alignments. These are development data. They cannot establish a discovery or estimate out-of-sample sensitivity.

| Source | Reference | Other training starts |
| --- | --- | --- |
| A6 | 1976-211-1933 | 1976-157-1051, 1976-184-1055 |
| A7 | 1976-184-0314 | 1976-073-1320, 1976-211-0435 |
| A74 | 1976-184-2307 | 1976-157-1135, 1976-211-2317 |
| A22 | 1975-249-1744 timing reference | [Five eligible records](../families/gravity/predictions.csv) |

For each new family, learn common signs and delays by correlating both horizontal channels at stations 15 and 16 with the reference at 120–600 s. Shift each other record by up to 180 seconds. Report a leave-one-out comparison on S17 at those signed offsets using the [existing 1.4–1.8 Hz decoder](../families/gravity/gravity.py), with ±0.25 s allowance and 0–600 s templates. Assess whether at least two records per source have a matching positive signal stronger than 99% of same-tape shifts. Report excluded groups. Inspect PSE data availability for the independent stations. Avoid data-driven alignment on S17.
