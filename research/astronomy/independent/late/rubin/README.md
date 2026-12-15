# What the public Rubin searches can tell us

There was **no usable test of motion** in these two sources.

- The [Fink public alert broker](https://doc.lsst.fink-broker.org/services/api/conesearch/) returned an empty list in all [41 cones](fields.csv) covering the forecast from 1 November 2025 to 15 December 2026 at 00:00 UTC. The documentation's example field returned one object using the same API and columns. We requested all available times. With no alerts in the fields, we could not evaluate any target or comparison pairs in the [original plan](../plan.md).
- We compared 3,758 positions for 346 bodies in the OpenRSI Astronomy team's [public release](https://huggingface.co/datasets?search=decam-tno-candidates) against the X05 forecast at each listed UTC observation time. The nearest was 26.83° away. This is a selected list of detections associated with particular bodies. It cannot tell us whether the underlying images cover this path.

Neither search establishes an absence of C024. The broker groups detections and [solar system associations have varied over time](https://doc.lsst.fink-broker.org/data/issues/). We did not access [proprietary Rubin products](https://rubinobservatory.org/for-scientists/data-products/recent-data-releases).

Use the [same Python environment](../../README.md#reproduce-the-results) as the earlier tests. The second command requests public cone summaries and caches them locally. Fresh responses may differ. The final command takes the release's `rubin_detections.csv` from revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92` and verifies its SHA-256 before calculating separations.

```sh
python -IB forecast.py --check
python -IB fetch.py
python -B check.py --control
python -B release.py /path/to/rubin_detections.csv
```
