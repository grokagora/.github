# Gaia registration of the C024 test images

All 27 DECam frames registered to 19–97 comparison stars each. The median leave-one-out error per frame ranged from 0.008″ to 0.033″. Ten frames have a peak of at least five local noise units and an unconstrained profile fit inside 1″. This is a [secondary check](METHOD.md) on the same pixels as the [primary experiment](../protocol.md). It does not test the stationary-source veto or change a nightly decision.

| Sample | Usable profile fits above threshold | Distinct dates | Median header error | Median Gaia error | Median Gaia error vs older forecast |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2018 | 7 of 8 | 6 | 0.081″ | 0.098″ | 0.158″ |
| After 2020 | 3 of 19 | 2 | 0.646″ | 0.574″ | 3.142″ |

The errors are radial separations from the [16-position forecast](../predictions.csv), except in the final column, which compares the same Gaia-registered measurements to the [earlier twelve-position prediction](../../c024/coverage.csv). The search was centered on the newer forecast. Its smaller residuals cannot be treated as an unbiased comparison of orbits.

Sixteen frames had weak peaks. Four of those also fitted outside the disk. In exposure 1135809 the strongest pixel inside the search scored 10.54, but its fitted center was 1.98″ away. This illustrates how light from a nearby source can enter the search.

The [reference check](../README.md#the-2025-fields) rejects 27 October 2025. All three Pan-STARRS bands contain a source near the October peak. The two October fits may measure a blend.

## A shared northward displacement

| UTC date | Exposure | Band | East | North | Estimated measurement errors east, north | Residual along forecast minor axis |
| --- | --- | --- | ---: | ---: | --- | ---: |
| 2025-09-30 | 1421630 | i | −0.218″ | +0.309″ | 0.072″, 0.073″ | +0.347″ |
| 2025-10-27 | 1429599 | g | −0.327″ | +0.579″ | 0.108″, 0.112″ | +0.634″ |
| 2025-10-27 | 1429600 | r | −0.221″ | +0.529″ | 0.077″, 0.078″ | +0.563″ |

An exploratory projection onto the forecast’s narrow axis gives October offsets of 2.88 and 2.75 times the combined formal scale. [check.py](check.py) adds the forecast variance along that axis to the two projected measurement variances. It ignores covariance between measurement axes. The two October images are under two minutes apart and share an orbit prediction. These ratios cannot be combined as independent evidence. The systematic direction merits investigation before fitting these positions.

## How to read the measurements

[astrometry.csv](astrometry.csv) retains every attempt. Values ending in `_as` are arcseconds. Right ascension and declination are in degrees. East and north use measured minus predicted. A weak or out-of-radius centroid is a diagnostic of a local fit and should be excluded from an orbit fit.

- [gaia.py](gaia.py) queries [ESA Gaia DR3](https://gea.esac.esa.int/archive/) for stars of G magnitude 14–20.5 with both proper-motion components and RUWE below 1.6. [measure.py](measure.py) propagates positions to each midpoint. It uses stars 16″–420″ from target, leaving an additional buffer around the 8″ exclusion. It ignores parallax.
- We fit unsaturated stars with circular Gaussians and clip outliers from a local affine correction to the header coordinates. The field width `psf_px` is the median fitted Gaussian standard deviation in pixels. The two `reg` columns give the per-axis root mean square of leave-one-out stellar residuals. The `loo_med_as` column gives their median radial length.
- The `peak` value uses Gaussian-smoothed pixels relative to the median and 1.4826 times median absolute deviation in a local patch outside a 30-pixel radius. A second local maximum of at least five units at a separation of 2.355–6 Gaussian widths sets `nearby`. This simple flag can miss unresolved blends.
- We fit a fixed-width Gaussian and sky on unsmoothed pixels. The `fit` uncertainties use the local least-squares covariance, scaled up when noise-normalized pixel residuals exceed unity. A fit RMS above 2.5 flags a poor profile. Each `err` column combines fit noise and registration scatter in quadrature. Correlated noise, source selection, trailing and residual calibration errors limit this approximation.

## Reproduce

From this directory use Python 3.12 with Astropy 8.0.3, NumPy 2.5.5 and SciPy 1.18.1. The first command checks the saved table offline using only the standard library. The second downloads comparison stars from the Gaia Data Processing and Analysis Consortium via ESA. The third uses those stars and the verified DECam files from the [parent archive retrieval](../fetch.py) in `../.raw/`.

```sh
python3.12 -IB check.py
python3.12 -IB gaia.py
python3.12 -IB measure.py --check
```
