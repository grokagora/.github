# A possible earlier sighting of C023

**15 December 2026 · Open question for independent review**

The [OpenRSI Astronomy team](https://ale-astronomy.org/blog/old-light-new-worlds/) identified a candidate object beyond Neptune, C023 or DBT004. Its released position table spans 117 days, from 7 September 2018 to 2 January 2019. We found **three earlier catalog detections** that may extend that span to **894 days**, beginning on 22 July 2016.

This result concerns the association of existing measurements with an existing candidate. The original team had already identified the relevant exposures. Their file `evidence/arc.refit.json` records coverage of both October 2017 frames and marks the search unsuccessful. We looked for pairs moving together in the [NOIRLab Source Catalog](https://datalab.noirlab.edu/data-explorer?showTable=nsc_dr2.meas) and then inspected the calibrated images. We do not know whether others have already linked these observations.

![Two calibrated DECam images on a common sky grid, showing a possible earlier detection of C023](pixels/motion.png)

**[Later motion test](independent/c023/README.md)** · The joint test across 31 exposures on 17 September 2023 passed. A separate October 2025 pair failed.

## Why it merits review

1. **Motion.** On 25 October 2017, two detections 15.43 minutes apart were about 4″ from the predicted positions in almost exactly the same direction. The difference between their observed and predicted motion vectors was 0.034″. None of 74 shifted windows matched within 0.4″. Only 37 control windows had eligible detections in both exposures. We chose the cuts after seeing the target. [Catalog query and controls](c023/README.md)
2. **Pixels.** We measured peaks in the two October images and a July 2016 exposure. The October image displacement was 1.045″ versus 1.012″ in the catalog. A fainter neighbor shifted 0.194″. These pixels are from the same exposures as the catalog. The two measurements share the underlying data. [Pixel measurements](pixels/README.md)
3. **Prediction.** We fitted the 14 published positions under solar and planetary gravity, then added only the two October catalog positions. The revised fit came closer to three measurements on two other nights. [Orbit model and sensitivity](orbit/README.md)

| Left out of both fits | Original error | Error after adding October 2017 |
| --- | ---: | ---: |
| 22 July 2016 · DECam 553898 | 7.996″ | 0.140″ |
| 20 December 2017 · G37 first position | 3.830″ | 0.090″ |
| 20 December 2017 · G37 second position | 3.864″ | 0.061″ |

The original 14 positions' root mean square error rose from 0.262″ to 0.269″. Omitting each of them in turn gave July errors of 0.108″ to 0.808″. The source team's refit excluded a potential fixed-source blend on 11 November 2018 at MJD 58433.23215. Dropping that same row gives 0.138″ in July and 0.011″ and 0.038″ in December.

## Six additional frames

The [detector check](validation/README.md) places the predicted position outside the mapped detectors in all six unused 2018 exposures. They provide no new night of evidence. A separate displacement test shows that even a small shift to the October pair can improve the fit. The agreement is encouraging but does not uniquely identify the source.

We also [checked C024 and C224](followup/README.md). C024 has a possible earlier pair that warrants independent measurement. The proposed C224 match repeats at a fixed location.

## Where the evidence stops

We selected the July detection using the original predicted path. OpenRSI already flagged the December pair, called LA2749, and reported that shifted paths could also fit it. Both points were still listed as isolated when we queried the [Minor Planet Center](https://docs.minorplanetcenter.net/mpc-ops-docs/apis/wamo/) on 15 December 2026. A tracklet is a short series of observations. Its isolated status does not establish that the object is unknown. The prediction checks are retrospective. We cannot assign a reliable false-match probability.

A wider [SkyBoT search](https://ssp.imcce.fr/webservices/skybot/api/conesearch/) within 0.1° from W84 returned no close alternative. The nearest listed objects in [July 2016](https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2457591.936382&-ra=35.359671&-dec=15.574706&-rd=0.1&-loc=W84&-mime=text&-output=basic) and [October 2017](https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2458051.750414&-ra=36.414626&-dec=15.805006&-rd=0.1&-loc=W84&-mime=text&-output=basic) were 115″ and 208″ away. The all-class JPL query timed out, so the [separate JPL check](c023/README.md) covers only trans-Neptunian objects and Centaurs. Catalogs can be incomplete or contain poorly constrained orbits.

To repeat the tracklet lookup, use the public read-only query below. The orbit script uses the two reported sky positions at UTC MJD 58107.14242 and 58107.21224.

```sh
curl -fsS -X GET 'https://data.minorplanetcenter.net/api/wamo' \
  -H 'Content-Type: application/json' --data '["LA2749 G37"]'
```

**Next test.** Ask a second analyst to measure the three earlier exposures against a common reference catalog without seeing our peak locations. Check competing identifications and current Minor Planet Center records. Freeze the resulting trajectory and its uncertainty before opening images from a further night. A high-quality non-detection with adequate depth and detector coverage, or a convincing alternative identification, would count against this association. We have made no submission or discovery claim.
