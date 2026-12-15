# Did the source move as forecast?

The two 12 October 2018 exposures agree most closely with the predicted motion. The 14 July 2024 fit only narrowly meets the [preselected diagnostic criteria](plan.md). The 16 July fit fails. The other two pairs span less than two minutes each and cannot distinguish the predicted motion from a stationary source at this precision.

| UTC date | Frames | Minutes | Predicted shift (east, north) | Fitted shift (east, north) | Vector error | Improvement | Outcome |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2018-10-12 | 2 | 60.26 | −2.811, −0.999 | −2.709, −0.998 | 0.102 | 77.96 | Pass |
| 2023-11-03 | 2 | 1.98 | −0.104, −0.029 | −0.334, +0.409 | 0.494 | 1.72 | Too short |
| 2024-07-14 | 4 | 32.98 | +1.539, +0.240 | +0.986, +0.161 | 0.559 | 11.80 | Marginal pass |
| 2024-07-16 | 5 | 49.26 | +2.215, +0.333 | −0.042, +2.336 | 3.018 | 7.66 | Fail |
| 2025-10-27 | 2 | 1.97 | −0.097, −0.027 | +0.015, −0.100 | 0.133 | 0.42 | Too short |

Shifts and errors are in arcseconds from first to last exposure midpoint. Improvement is the decrease in noise-weighted squared residuals from fitting motion. The [nightly fits](motion.csv) report offsets from the [locked predictions](../predictions.csv), with east and north positive. First and last give the fitted amplitudes in model noise units. The October 2018 fit has endpoint contrasts of 8.83 and 10.50 and a midpoint error of 0.017″. The July 14 vector error is only 0.041″ inside the 0.6″ limit. July 16 ends with a contrast of just 0.58. That fit gives little information about actual velocity.

Of the [222 usable controls](controls.csv) on the three longer nights, 24 improved by at least 9 over a stationary fit, but none met every criterion. There were 80 usable controls on each passing night and 62 on July 16, where 18 lacked complete patches. The 160 short-pair controls are excluded from this count. These comparisons cannot establish a false-positive probability.

## Interpretation and reproduction

The fit uses the image-header astrometry and detector FWHM from the inventory. It projects sky displacements to pixels with the local WCS derivative and solves separately for each frame’s flux and sky. The stationary and moving fits use identical unsmoothed pixels. Free fits can drift toward noise or nearby sources, sometimes beyond the patch in a weak frame. Relative registration errors, blends and seeing changes can bias the inferred displacement. With two exposures a straight line can join any two apparent positions. This diagnostic uses the same pixels as the [primary screen](../protocol.md) and cannot overturn a failed night.

The offline check needs the 15 calibrated CCD files for these five dates in `../.raw/`. From this directory run

```sh
uv run --offline --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -IB run.py --check
```

Append `--cache <directory>` for another local image folder. Use `--night 2018-10-12` without `--check` to print one night without writing files. The [archive manifest](../archive.csv) identifies the NOIRLab exposures and detector extensions.
