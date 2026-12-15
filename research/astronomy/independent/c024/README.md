# Two nights of motion along the predicted C024 path

On 15 December 2026 we screened released DECam exposure metadata and tested two dates absent from the published C024 DECam coverage list. Both images contain a peak within 0.42″ of the forecast. Over 24 hours, 11 minutes and 40 seconds the peaks moved 79.90″, with a vector difference of **0.056″** from the predicted motion. The two dates extend the [earlier proposed arc](../../followup/README.md) to 14 measurements spanning about five years if the association holds.

The [predictions](primary.csv), [test rules](PLAN.md) and [orbit code](track.py) were recorded in commit `71118ca` before we inspected any new pixels or source detections. No 2020 measurements entered that forecast. Neither the association nor a designation has been independently adjudicated.

![Two predicted sky positions observed on both nights](motion.png)

Each column follows one fixed patch of sky. The source appears at the first forecast position on 13 November and the second on 14 November. The four panels span 14″ each and share one contrast scale. Crosshairs mark forecasts, with north up and east left. [Plot code](plot.py) uses the same smoothed pixel scores as the test.

## Results

| UTC midpoint | DECam | RA (°) | Dec (°) | Offset (″) | Score | Opposite night |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2020-11-13 03:44:26.533 | [953779](https://astroarchive.noirlab.edu/api/retrieve/4848c60f160127754c64357e86e4e244/?hdus=0,52,53) | 45.586569805 | 12.937081482 | 0.412 | 34.481 | 0.250 |
| 2020-11-14 03:56:06.601 | [954075](https://astroarchive.noirlab.edu/api/retrieve/c045956183dd49a28274813bfccbc5fd/?hdus=0,52,53) | 45.564700562 | 12.930889762 | 0.367 | 29.138 | 2.690 |

The displacement was 76.732″ west and 22.290″ south. The prediction was 76.778″ west and 22.321″ south. We use the mean predicted declination for these components. The locked test compares the residuals in each prediction's own local tangent plane. The centroids lie 0.412″ and 0.365″ west of their forecasts, so the small *difference* between errors does not imply a 0.056″ absolute astrometric accuracy.

Each score measures a smoothed peak relative to the robust scatter in its image. Both exceeded the required 5.0. Neither position had a peak reaching 4.0 within 1″ in the other image. That argues against two fixed background sources. We used the image coordinate solution directly. The circular profile fit does not model trailing, and residual calibration errors or blends remain possible.

**No shifted track passed among 288 tested.** Of those, 263 missed the brightness threshold on at least one night, 13 had unstable fits, five had a centroid outside the 3″ search radius and seven missed the 0.8″ motion tolerance. None were missing. The [full trial table](trials.csv) includes the target at (0, 0), east and north shifts in arcseconds, positions in degrees and the vector mismatch in arcseconds. The controls share the images and may include structured backgrounds. They do not measure a global false-alarm probability.

## How we selected the two exposures

The [OpenRSI Astronomy and contributors release](https://huggingface.co/datasets?search=decam-tno-candidates), revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92`, contains ten rows in `bodies/C024/decam_coverage.csv` with SHA-256 `e7e5c587f491be3f2624223ba09c73d7ee115852847b7b18bb7b4236ce51340a`. We excluded all eight listed UTC dates including 14 November 2018. The 2015 and 2016 dates also contributed to the orbit. Unlisted dates are new to this test. The public table cannot establish whether anyone previously searched them.

We queried the [NSF NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/api/docs/) for DECam InstCal images of 30 to 1,800 seconds released by the screening date. The four rectangles in [inventory.py](inventory.py) cover the track with a margin. Returned start dates run from 4 November 2012 to 10 March 2026. A five-day interpolated ephemeris filtered out pointing centers more than 1.3° from the predicted path. Repeated reductions count once per exposure, preferring version 1. We recomputed exact forecasts for nearby midpoints. The model uses the [nine published positions](../../followup/c024.csv) with their listed weights, the [three earlier proposed positions](../../followup/peaks.csv) at 0.20″ per coordinate and the [perturbed orbit model](../../orbit/run.py).

| Metadata screen | Count |
| --- | ---: |
| Image products in the corridor | 2,710 |
| Unique exposures | 1,812 |
| Unique exposures within the pointing cut | 58 |
| Exposures on previously listed dates | 12 |
| Other exposures with prediction outside CCD polygons | 17 |
| Other exposures with prediction inside a CCD | 29 |
| Distinct UTC dates among those 29 | 19 |

The [coverage table](coverage.csv) records the signed margin in arcseconds from each prediction to the nearest supporting edge of the best detector polygon. Positive means inside. Corners are approximate, and geometric coverage alone says nothing about masks, blends or depth. We did not inspect the other 27 on-detector exposures for this test. These counts apply to the selected archive products and sky rectangles. They cannot rule out coverage elsewhere.

The two longest eligible exposures were a 430-second and a 620-second VR image from CTIO Blanco program 2020B-0300. Both pointings place the prediction well inside N22. We obtained calibrated pixels through the [archive HDU service](https://docs.astropy.org/projects/astroquery/en/stable/noirlab/noirlab.html) after the cutout endpoint returned errors. Both files used zero-based detector index 52, corresponding to FITS extension 53. Our request retained the primary header and extensions 52 and 53. Only CCDNUM 53, the second extension of each returned subset, was measured. We verified the exposure number, detector, band, duration and midpoint and used the locked 0.08° square centered on (45.575746°, 12.933980°).

## Reproduction

Use Python 3.12 with NumPy 2.5.5, Astropy 8.0.3 and SciPy 1.18.1 from this directory. The first command checks the forecasts and exposure selection offline. The other two use curl and the public archive. The image check retrieves about 21 MB, computes both centroids and all 288 controls and compares the output to the saved trial table. The live metadata comparison may change as the archive adds new reductions.

```sh
python3.12 -B inventory.py
python3.12 -B measure.py --check
python3.12 -B inventory.py --archive
python3.12 -IB plot.py "$(mktemp -d)"
```
