# Does the moving source appear in the images?

**Yes.** The October 2017 source moves 1.045″ in the two calibrated DECam images. A nearby peak shifts 0.194″. Measuring relative to that neighbor gives 1.207″ of displacement. The neighboring source is faint, so we retain the sky coordinates from the image headers and treat the difference as a warning about precision.

![Two r-band images on a common sky grid. The candidate shifts west and slightly south, while a fainter neighbor moves less.](motion.png)

| Midpoint UTC, rounded | Exposure | CCD | Band | Offset from catalog | Peak / local scatter |
| --- | ---: | ---: | --- | ---: | ---: |
| 2016-07-22 10:28:23 | 553898 | 41 | z | 0.197″ | 7.74 |
| 2017-10-25 06:00:36 | 690572 | 37 | r | 0.012″ | 16.16 |
| 2017-10-25 06:16:01 | 690578 | 32 | r | 0.025″ | 17.27 |

These measurements use the version 1 calibrated images. The [catalog detections](../c023/matches.csv) use the LS9 processing of the same exposures. Reprocessing the pixels checks the source and motion in the images. It does not supply independent observations. One exposure in 2016 cannot show motion. Its fitted center differs from the catalog by more than either quoted coordinate uncertainty.

## Method

The [script](run.py) fetches 36″ cutouts near the catalog matches through [Astro Data Lab](https://datalab.noirlab.edu/docs/manual/UsingAstroDataLab/DataAccessInterfaces/SimpleImageAccessSIA/SimpleImageAccessSIA.html). It checks exposure and detector identifiers and calculates mid-exposure time from FITS headers. The two October cutouts share a center. We found the brightest point within 15 pixels of each cutout center after smoothing with a Gaussian using the header's image width. We fitted an unweighted circular Gaussian of that width plus a flat sky to the original pixels within six pixels of the peak. The brightest peak between 20 and 45 pixels from the center provides a local comparison in October. The fit converts to sky coordinates using the header solution.

[Peak scores](peaks.csv) count units of median absolute deviation scaled by 1.4826 after smoothing and sky subtraction. The figure interpolates those smoothed maps on a common grid, clipping the displayed range at −2.3 and 13 units. The search was targeted and neighboring pixels are correlated. These scores cannot serve as detection probabilities.

## Reproduce

Use Python 3.12 with NumPy 2.5.5, SciPy 1.18.1, Astropy 8.0.3 and curl. Matplotlib is only needed for the figure. From this directory run

```sh
cache=$(mktemp -d)
uv run --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python run.py --cache "$cache"
uv run --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 --with matplotlib python figure.py "$cache"
```

The first command verifies the saved table. Pass `--write` to replace it. The optional [figure script](figure.py) uses the cached October cutouts. Astropy reports legacy coordinate keywords and derived end times for these headers.

Data come from the Dark Energy Camera Legacy Survey (DECaLS, program 2014B-0404), Blanco 4 m telescope, Cerro Tololo Inter-American Observatory, NSF NOIRLab. The Dark Energy Survey collaboration built DECam. See the [complete survey acknowledgments](https://www.legacysurvey.org/acknowledgment/).
