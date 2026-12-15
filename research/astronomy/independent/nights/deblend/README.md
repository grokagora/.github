# C024 after subtracting the fixed sky

**15 December 2026 · None of the three preselected comparisons passed.** The July 2024 images favor a moving source near the forecast. The September 2025 source is faint or absent in an earlier DECam exposure. In October an older object contributes light close to the forecast. These results leave the [17-night conclusions](../README.md) unchanged.

We selected four dates after seeing their original results. We [fixed the method](protocol.md) in [commit 6eff2bb](https://github.com/grokagora/.github/commit/6eff2bb175f36cbca2dec87bf69ba795a313bca0) before measuring the extra DECam detectors. Those images show the same fields at times when C024 should have been elsewhere. They can test the background. Every candidate detection here still uses the original science images.

## Can the July images measure their own velocity?

We fitted one velocity to all nine r exposures, with independent brightness and position for each night. Both centers could move up to 1.2″ on either axis. The velocity search covered ±6″ per hour per axis. The forecast defines the center of each search box, so the two-day separation was already approximately specified. Only motion within each visit, over 33 and 49 minutes, determines the fitted velocity.

| Fixed sky estimated from | Best velocity east, north (″/hour) | Vector error (″/hour) | Improvement over stationary | Controls at least as high |
| --- | ---: | ---: | ---: | ---: |
| Other DECam dates | +2.00, +1.00 | 0.95 | 18.16 | 4 of 74 |
| Earlier Pan-STARRS1 images | +1.75, +0.63 | 1.02 | 18.54 | 3 of 74 |
| Only the same visit | +0.63, +2.88 | 3.25 | 26.53 | 2 of 74 |

The mean predicted velocity is (+2.75, +0.42)″ per hour. In the first row the fitted offsets were (−0.40, +0.20)″ on 14 July and (+0.20, −0.15)″ on 16 July. Both nights improved over a stationary fit, by 13.00 and 5.16 respectively. The target met the individual criteria. Four comparison fields improved more, even though their velocities disagreed with the prediction. The [rule](protocol.md) required beating all of them. The 0.95″ per hour error also falls less than one fine velocity grid step inside the tolerance. The result is sensitive to which images define the background.

**Testing a specified path gives a stronger result.** At the exact predicted coordinates and rates the two DECam difference scores were 4.83 and 3.99. Each beat all 74 corresponding controls. With only same-visit images those scores dropped to 2.96 and 2.10, still ahead of the same controls. This comparison assumes the motion we set out to measure. Without other dates, a stationary point source is indistinguishable from the fitted sky.

[All velocity fits](motion.csv) include two sensitivity checks. We added an ideal point source moving at the predicted velocity to 24 comparison fields, evenly spaced in grid order. The individual criteria were met in 20 of 24 at r = 22.5 and 2 of 24 at r = 23. These counts omit the comparison against the largest control. The added signal uses the fitted image response and has no additional photon noise or calibration error.

## What changed in 2025?

![Matched-filter maps for the 2025 DECam positions. September has a clear difference peak. October has a strong source in older images and a weak residual.](fields.png)

Each panel covers 10″. Crosshairs mark [the original predictions](../predictions.csv). All panels use the same score scale. Each uses its own measured point-spread function and noise, so subtracting the first displayed score from the second will not reproduce the third.

| Date | Earlier images | Exact difference score | Peak | Offset east, north | Controls at least as high |
| --- | ---: | ---: | ---: | ---: | ---: |
| 30 Sep, i | 1 | 6.31 | 7.44 | −0.25″, +0.25″ | 2 of 224 |
| 27 Oct, r | 13 | 2.10 | 2.39 | 0.00″, +0.25″ | 44 of 224 |

The September peak has no appreciable counterpart in the 4 November 2023 i exposure. Its estimated flux changed from −0.17 to +1.13 in units where a magnitude 22.5 source has flux 1. Negative estimates arise from noise. September remains a single-frame match without a velocity. Two comparison peaks exceed its score.

In October the estimated flux at the difference peak changed from 1.22 to 1.56. The [older r images](october.csv) show a strong source at (−0.45″, +0.80″) relative to the October r prediction. A different detector in the 30 September 2025 exposure independently places the i-band source at (−0.40″, +0.80″), just 27 days before October. The October r peak falls 0.39″ from the earlier r peak. Both a blend and measurement errors could contribute to this displacement. The [comparison table](contrast.csv) gives per-epoch flux estimates and a separate difference fit that weights spatial frequencies using both sets of images. Comparing to Pan-STARRS1 instead gives October difference peaks of 3.36 in g and 4.18 in r.

**Could the October image include a second source?** In an [exploratory fit](blend.py) we placed a point source at the forecast and allowed a separate flux for the older source at its combined i-band center. The additional component scored 2.27 in g and 4.54 in r. Moving the old source by 0.10″ on each axis toward the forecast reduces the r score to 3.71. Moving it as far in the opposite direction raises that score to 5.19. A Gaussian broadening of 0.40″ standard deviation at the original center gives 3.68. These assumptions matter too much to identify the second component. The [sensitivity table](shapes.csv) also tests the [September-adjusted forecast](../residuals/README.md). Each gain is the reduction in squared residuals from fitting both components to one image. None of these alternatives changes the primary result.

## How the subtraction works

[The detector manifest](detectors.csv) contains 45 field assignments to 39 unique DECam detectors, including 27 newly retrieved. Some July frames supply different patches to both fields. We used all selected images. A trial requires complete 64 by 64 pixel patches on every contributing image. The July comparison requires valid coverage in both fields and drops 150 shifts, mostly near detector edges. We kept the same 74 controls in the alternate reductions. Bright stars and detector defects can dominate individual fits. The grid shares pixels, and its ranks do not estimate false-alarm probabilities.

1. [Register and calibrate](frames.py) each field with [Gaia DR3](https://gea.esac.esa.int/archive/) stars 16″–420″ from the target. Propagate proper motion, fit an affine coordinate correction and resample at 0.262″ per pixel. Estimate a point-spread function from the median of normalized stellar stamps. Use the DECam header zero points to anchor common-star flux ratios. [Calibration details](calibration.csv) give the number of stars retained for the profile, median astrometric residual in arcseconds, flux scale for magnitude 22.5, estimated per-pixel noise and usable patch count including the target.
2. [Fit the sky](model.py) separately at each spatial frequency. After dividing by each image's noise, the response to a fixed sky is a vector of scaled point-spread functions across images. Project the data and the trial moving-source response perpendicular to this vector. The resulting inner product divided by the projected model length gives the signed score. In the two-image case this is related to [proper image subtraction](https://arxiv.org/abs/1601.02655). We remove the constant component, taper patch boundaries and approximate the background noise as white. Resampling and the stacked [PS1 images](references.csv) introduce correlations. Scores are in fitted noise units and cannot be interpreted as Gaussian significances.
3. [Search velocity and position](motion.py) on a 0.5″ per hour and 0.2″ grid, then refine locally at 0.125″ per hour and 0.05″. Compare the sum of squared positive scores with a separately optimized stationary fit. The improvement is a reduction in weighted squared residuals. The [single-exposure comparison](contrast.py) uses 0.05″ position steps. The column `match` records only the individual criteria in both trial tables. The required comparison with controls is separate.

## Reproduce

From this directory, the first command verifies the saved decisions using only the Python standard library. The others require Python 3.12 with the [pinned packages](../../README.md#reproduce-the-results) and curl. Local downloads stay in ignored directories. The [NOIRLab archive](https://astroarchive.noirlab.edu/) and [PS1 image service](https://ps1images.stsci.edu/cgi-bin/ps1cutouts) supply the reference images.

```sh
python3.12 -IB check.py
python3.12 -IB validate.py
python3.12 -IB ../fetch.py --fetch
python3.12 -IB ../registration/gaia.py
python3.12 -IB fetch.py --fetch
python3.12 -IB run.py --check --plot
```

[validate.py](validate.py) tests fixed-sky cancellation and flux recovery on synthetic data. The [fetch script](fetch.py) checks detector identities, times and hashes. Add `--metadata` to repeat the pointing and footprint queries. Later archive changes may alter the list.
