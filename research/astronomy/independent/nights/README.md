# C024 passed on seven of 17 nights, only one after 2020

A [further comparison using older DECam images](deblend/README.md) weakened the October signal. The July velocity fit fell short against shifted fields. No new positions entered the orbit.

**15 December 2026 · The test for repeated recovery fell short.** Six of seven nights in 2018 supported the predicted positions. Only 30 September 2025 passed among the ten later nights. The [rule set before inspecting the images](protocol.md) required at least four nights in two or more years, including at least two nights after November 2020.

The 2018 observations fall inside the time span of the original [OpenRSI Astronomy measurements](../../followup/c024.csv). They help check the proposed track. They cannot extend it into 2025. The September match comes from one exposure and gives no measurement of motion. **We would keep the 2025 position provisional and leave it out of an orbit update.**

![Scores by UTC date. Six nights in 2018 and one in September 2025 pass. Two bright peaks have fixed-sky counterparts and eight nights fall below six.](scores.png)

## What the images show

We tested all 27 remaining exposures in the [DECam inventory](../c024/coverage.csv) with the prediction on a detector. The November 2020 pair and the earlier CFHT measurements were already inputs to this forecast. We recorded the [forecast](predictions.csv), primary rule and secondary methods in [commit 373e856](https://github.com/grokagora/.github/commit/373e856b947c909c96c91f89b010547af7730dc2) before retrieving the new test images. No test measurement entered that fit.

| Sample | Exposures | Nights passing | Below threshold | Fixed-source veto |
| --- | ---: | ---: | ---: | ---: |
| 2018 | 8 | 6 of 7 | 1 | 0 |
| 2022–25 | 19 | 1 of 10 | 7 | 2 |

The [nightly scores](nights.csv) measure the strongest combined signal along a predicted path in units of local image noise. We required at least 6. The 2 October 2018 result of 5.977 falls short. On 3 November 2023 and 16 July 2024 too few frames also had individual scores of at least 3. Seeing, band, exposure time and detector edges vary. A weak score alone cannot rule out the proposed orbit.

Two of the three nights with enough time to measure a shift passed the separate [motion diagnostic](motion/README.md). On 12 October 2018 the fitted displacement differed from the predicted 2.983″ vector by **0.102″ in 60 minutes**. On 14 July 2024 the motion fit barely passed, but the primary score reached only 4.49. The 16 July fit missed by 3.02″. The November 2023 and October 2025 pairs each span under two minutes. Neither provides a useful motion test.

## The 2025 fields

![The September 2025 DECam peak has no obvious counterpart in the older image. A bright source appears close to the October prediction in both images.](fields.png)

Each row compares a DECam exposure with a Pan-STARRS1 stack of the same field in the same band. The panels span about 12″. The [figure](plot.py) shows filtered scores on the same display scale, from −3 to 11. The two instruments have different responses and depths. The images do not measure a change in flux directly.

- **30 September.** Exposure 1421630 scored 8.55. The strongest nearby Pan-STARRS signal was 1.61, below the veto threshold of 5. The [Gaia-calibrated centroid](registration/astrometry.csv) is 0.378″ from prediction. One of 224 control tracks passed at least as strongly.
- **27 October.** The g and r exposures scored 9.18 together. The older r, i and z images reached 9.99, 8.95 and 7.18 within 1″ of the selected positions. This field fails the fixed-source check. A blend remains possible. The other veto, on 18 September 2022, had a reference score of 14.19.

The [Gaia reduction](registration/README.md) placed both late-2025 peaks north of the forecast. A [retrospective fit](residuals/README.md) including September still leaves the October peak 0.415″ north. The older source near October can bias that centroid. Neither the motion test nor a revised fit can override a failed primary test.

## Nearby controls and catalog checks

The [complete trial table](trials.csv) includes one target and 224 shifted paths per night. Of 3,808 control trials, 3,321 had sufficient coverage and 22 passed the signal and reference criteria. No single shift passed on two nights. Coverage varied from 98 to 224 usable controls per night. The shifted paths share pixels, reference images and selection effects. The counts describe this field and do not give a false-alarm probability.

A [SkyBoT search](catalog/README.md) found no nominal position within 28″ of the seven passing measurements. Two catalog objects had stated position errors larger than their separations. The catalog query varied on repeat. A separate reduction of the September image and a second late epoch free from blends would be more informative than another fit to these same peaks. C024 was reported by [OpenRSI Astronomy](https://ale-astronomy.org/blog/old-light-new-worlds/). We have made no discovery claim or submission.

## Reproduce the test

From this directory, the first command verifies the saved decisions and all controls offline using only Python 3.11 or later. For the image replay use Python 3.12 with the [pinned packages](../README.md#reproduce-the-results) and curl. Files under `.raw/` remain local.

```sh
python -IB check.py
python -IB forecast.py --check
python -IB fetch.py --fetch
python -IB references.py --fetch
python -B measure.py --check
python -B plot.py
python -IB motion/run.py --check
python -IB registration/gaia.py
python -IB registration/measure.py --check
python -IB residuals/run.py --check
```

[Archive IDs and subset hashes](archive.csv) identify each calibrated DECam detector from the [NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/). The [reference manifest](references.csv) records three 704-pixel cutouts per night from the [Pan-STARRS1 Surveys and public archive at MAST](https://ps1images.stsci.edu/cgi-bin/ps1cutouts). The hashes cover big-endian float32 pixel arrays. We use the first prediction each night as the cutout center. The image coordinates come from each header. A first retrieval requested redundant centers on multi-frame nights. Repeating those downloads at the first forecast changed two reference scores by less than 0.005 and left all decisions unchanged.

The [measurement code](measure.py) requires a complete 1″ disk in at least two reference bands per exposure. A visible peak in a third, partially masked band can still veto a path. [Frame coordinates](frames.csv) are grid maxima along the chosen path. For profile fits and calibration errors see the [Gaia DR3 comparison](registration/README.md). The [trial table](trials.csv) records shifts and offsets in east and north arcseconds. The `passed` column applies the individual path criteria before the nightly comparison to other controls. The nightly `passed` and `as_strong` columns count controls only.
