# Search of the isolated tracklets

The only passing pair was **LA2749** at G37 on 20 December 2017, the control already identified by OpenRSI. The updated C023 trajectory predicts the two positions within 0.047″ and 0.023″ without fitting them. No additional pair passed for either candidate.

| Path | Rows within 120″ of the geocentric prediction | Within 3″ after correcting for observatory | Qualifying pairs | Shifted tracks with a pair |
| --- | ---: | ---: | ---: | ---: |
| C023 | 2 | 2 | 1 known control | 0 / 24 |
| C024 | 10 | 0 | 0 | 0 / 24 |

We read 8,929,321 lines on 15 December 2026. A loose sky and date cut retained 1,967,372 optical records for interpolation against both paths. We used two-day geocentric samples and cubic interpolation for the broad cut. We then recomputed the directions at the actual observatories and observation times. The closest of the ten C024 measurements was 70.74″ away. The file is a changing collection of unmatched observations. It excludes many observations that were never submitted and others already associated with orbits. This test cannot establish whether a candidate has a designation.

## Repeat the scan

[The fixed criteria](protocol.md) include the archive digest. The [checkpoint table](checkpoints.csv) samples the search paths every 90 days. The downloaded archive is approximately 130 MB. Use the Python environment described in the [research overview](../README.md).

```sh
curl -fsSL https://minorplanetcenter.net/iau/ITF/itf.txt.gz -o /tmp/mpc-itf.txt.gz
curl -fsSL https://minorplanetcenter.net/iau/lists/ObsCodesF.html -o /tmp/mpc-codes.html
python -IB predict.py | diff -u checkpoints.csv -
python -IB scan.py /tmp/mpc-itf.txt.gz /tmp/mpc-codes.html
```

The [Minor Planet Center](https://docs.minorplanetcenter.net/mpc-ops-docs/identifications/) updates its live file. If the hash differs, append `--updated` to run a new search over the same dates. Such a run may have different coverage and results.
