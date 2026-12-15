# Could six more images test C023?

**The updated track misses the mapped detectors in all six exposures.** We froze the [16-position orbit](../orbit/README.md) using the original 14 observations and the October 2017 pair. We checked every 2018 DECam entry whose detection field was empty. These frames were known to have no listed detection when we wrote the [test plan](protocol.md).

| Date in 2018 | Frames without a listed detection | Distance outside nearest mapped CCD |
| --- | ---: | ---: |
| August 9 | 2 | 291″ and 293″ |
| September 7 and 8 | 2 | 59″ and 43″ |
| October 14 and 15 | 2 | 363″ and 304″ |

As a geometry check, the two frames **with** known detections from the same September nights placed the prediction inside the correct N25 detector by 111″ and 123″. The [coverage table](coverage.csv) gives signed distances to the nearest [Legacy Surveys DR10](https://www.legacysurvey.org/dr10/files/) CCD polygon. Negative values mean inside. We used straight edges in a local sky projection and verified the closest detector's exposure name against the [survey viewer](https://www.legacysurvey.org/viewer/). The map can omit detectors and does not resolve pixel masks.

The NOIRLab query service reported a database connection error. We could not run the proposed NSC catalog search and control grid. The geometry gives no reason to interpret the six empty entries as evidence against the orbit, even where the release estimated high signal to noise.

## How precisely does October predict the other nights?

We kept the October pair's measured motion and varied its midpoint. We compared predicted positions with the withheld July 2016 detection and the two December 2017 G37 measurements. All three checks were selected with prior knowledge of the track. This test probes sensitivity to the October positions.

The nominal squared Mahalanobis distance across the six withheld coordinates was **0.0435**. Lower scores mean better agreement. The best of 3,721 grid positions scored 0.0949. But the grid steps were 0.035″ and 0.576″ along its axes. A continuous search found that shifting the pair by just **0.074″ east and 0.006″ north** gave a better score of 0.00835. A full orbit refit confirmed that improvement. The ellipse of equally good or better shifts has semiaxes of 0.023″ and 0.081″ around this optimum. These are small compared with the adopted 0.15″ October coordinate error. The grid rank cannot establish a unique association or a false-match probability.

[The calculation](displacement.py) projects the original orbit covariance to all five positions together. It conditions on the October pair using a linearized update and retains correlations across the withheld coordinates. The largest prediction difference from refitting the actual pair was below 0.001″ per coordinate. July uses a 0.088″ coordinate error. We assumed 0.30″ for G37. [Sensitivity runs](alternatives.csv) halved and doubled that assumption and separately added a shared nightly error of 0.10″ per axis. The continuous search improved on the observed pair in every case. We used the withheld positions to select the optimal shifts. They are diagnostic only and never update the adopted trajectory.

## Reproduce

From the repository root run

```sh
uv run --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB research/astronomy/validation/run.py --check
```

Append `--live` to retrieve the [detector polygons](https://www.legacysurvey.org/viewer/ccds/?ralo=38.35&rahi=39.95&declo=16.05&dechi=17.05&layer=ls-dr10) and verify the distances. The default check verifies positions, coverage signs and displacement results offline. [Frame metadata](frames.csv) is an extract of `bodies/C023/decam_coverage.csv` from [OpenRSI Astronomy and contributors](https://ale-astronomy.org/blog/old-light-new-worlds/) at revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We added exposure numbers and detection status.
