# C023 in DECam imaging beyond the discovery arc

**A source moves as predicted on 17 September 2023. The October 2025 pair failed the separate forecast test.** A single September 2025 image has a possible match. It cannot establish motion.

The [protocol](protocol.md), predictions and detector metadata were recorded in commit `a39d29a` before examining these test images. The 17 fitted positions end on 2 January 2019. We excluded G37 LA2749 and kept the two 2025 results out of the September 2023 search. The source team's unpublished run lists may overlap these nights. We can establish that the nights were withheld from our fit and absent from the source coverage table. We cannot establish priority or an official identification.

## Primary motion test

All 31 DECam exposures from proposal 2022B-563562 were usable over 76.06 minutes on 17 September 2023. The forecast had formal principal uncertainties of 6.82″ and 0.27″ at the middle exposure. One [peak](peaks.csv) passed the full test, 2.853″ west and 0.272″ south of the forecast. Its moving score was 36.01 against 29.99 for the best stationary position. The first and last nine exposures scored 25.49 and 8.60. The two measured group offsets differed by 0.141″, inside the 0.45″ tolerance. None of the [20 displaced strips](strips.csv) passed. Every strip had all 4,641 search positions available. The scores are contrasts, with correlated pixels and repeated searches. These controls do not establish a false-positive probability.

As a diagnostic, we then fitted an unconstrained straight line to the unsmoothed images. A circular Gaussian of the header FWHM and a constant sky were fitted in a 27 × 27 pixel patch in each frame, with free nonnegative flux. A common position and velocity minimized the squared residuals in units of each frame’s robust pixel noise. At MJD 60204.387751223 UTC the fitted position was RA 49.565054°, Dec +18.824176°. The [velocity](motion.csv) was −1.564″/hour east and −0.393″/hour north, against −1.579 and −0.428 predicted. The difference is 0.038″/hour. The comparison rows are other candidate peaks with stationary score ≥25. Some sample the same source. Their speeds were below 0.30″/hour. The improvement column is the decrease in squared residuals from allowing motion. The Gaussian approximation, source blends and residual calibration errors limit this check. Only the original grid offset determined the [transferred forecasts](transferred.csv).

## Separate forecast and exploratory checks

| UTC night | Test | Result |
| --- | --- | --- |
| 27 Oct 2025 | Two 90 s exposures in g and r | Failed. The [pair](october.csv) peaked 1.2″ north at 2.50 combined, below the required 5. The individual scores there were 0.91 and 2.63. Seven of 120 controls scored higher. Two passed all cuts. |
| 30 Sep 2025 | Single 90 s i exposure | Exploratory match. The [peak](extra.csv) scored 8.16 at 0.4″ east and 0.1″ south of the forecast, near RA 53.437116°, Dec +19.499584°. At the forecast itself the score was 7.27. |
| 30 Aug 2023 | Single z exposure | The projected position lay 1.25″ outside the image. No usable pixels within the search window met the edge cut. |
| 3 Jan 2019 | Single g exposure | The projected position lay 0.13″ inside the edge. No positions passed the 5″ margin. |

The DECam headers give [nominal five-sigma depths](depth.csv) of 21.05 in g and 21.32 in r on 27 October 2025. The [2017 r measurements](../../c023/matches.csv) were 22.40 and 22.59. Similar brightness in 2025 would put the object below the October depth. A failed transfer gives little evidence against the trajectory under those conditions. The September 2025 i frame reached 23.40. The scores at the forecasts, seeing and depth estimates come from the image headers and the same smoothing procedure used for the search.

After seeing the September 2025 peak we applied the October control grid to it. Of 120 [windows](september.csv), 76 were fully usable, 11 partially usable and 33 outside the margin. Four complete windows scored at least 5 and three reached or exceeded the candidate score. The separate [Pan-STARRS static-sky check](../ps1/static.csv) shows a bright source 4.91″ away. Contamination is possible. This exposure remains tentative.

## Archive coverage

The [NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/) search used [file and HDU metadata](https://docs.astropy.org/projects/astroquery/en/stable/noirlab/noirlab.html) for DECam images from September 2012 through 15 December 2026. A box spanning 23°–58° in right ascension and 10.5°–21.5° in declination returned 15,750 raw files and 4,676 calibrated files. A 1.4° pointing cut around the [17-position forecast](predictions.csv) retained 91 distinct UTC midpoints, including all 22 from the original coverage table. There were 136 nearby calibrated files because of multiple reductions. We preferred pipeline v1 or a1 where available.

The [metadata table](exposures.csv) contains the closest detector box for each selected reduction. Of 90 calibrated exposures, 55 had nominal positions inside the archive's rectangular detector bounds. Sixteen of these appear in the original 22-row table. Three more were taken on 4 September 2018, a night consistent with a separate image stack described by the source team. We excluded them. The 36 others form the five test nights in the [locked protocol](protocol.md). One 2014 exposure had only raw data and no usable archive detector bounds. The search found no 2026 pointing within 1.4°. Archive indexing, public availability and detector gaps limit coverage.

The signed gap is the larger of the east-west and north-south distances to the bounds in arcseconds. Negative values indicate a point inside the bounding box. Corners, distortion and masks still matter. The archive's HDU indices start at zero for the first image extension. Data Lab counts the primary HDU as extension zero.

## Reproduction

Run in this directory with Python 3.12 and the packages pinned below. The first command checks the forecasts offline. Append `--live` to repeat the full metadata query, which can change as the archive is updated.

```sh
run_python() {
    uv run --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB "$@"
}
run_python run.py --check
run_python fetch.py primary
run_python fetch.py transfer
run_python fetch.py extra
run_python measure.py --transfer --extra --check
run_python diagnostics.py --check
```

[OpenRSI Astronomy and contributors](https://ale-astronomy.org/blog/old-light-new-worlds/) supplied the original C023 astrometry at revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The forecast adds [three candidate detections](../../c023/README.md) and uses the [planetary model](../../orbit/README.md). The [NOIRLab Astro Data Lab](https://datalab.noirlab.edu/) supplied the primary cutouts and the January 2019 frame. For the other images, its cutout service returned HTTP 500. We downloaded individual calibrated extensions from the [Astro Data Archive](https://astroarchive.noirlab.edu/) and cut out a 0.05° square using header WCS. The [cutout manifest](cutouts.csv) records exposure and detector IDs and local SHA-256 digests. The extra and transfer images are from proposal 2019A-0305 except the January 2019 frame from 2014B-0404. Image data stay in the local cache. No measurements were submitted.
