# Which star sets the four-hour rhythm beside Kepler-136?

**In 27 paired visits, the brightness pattern predicted from Palomar tracked the faint eclipsing binary beside Kepler-136 much more closely than it tracked the planet host.** The correlations were **+0.893** for the pair and **−0.209** for the host. We used the same prediction at both stars, without retuning the frequency or phase on those visits.

The source of the variation matters because light from the pair can enter measurements of the planets’ transits. Between 2018–20 and 2021–25, the fitted brightness cycle lengthened by about **0.94 seconds**. The paired Gaia visits end in 2019. They cannot establish whether the orbit changed.

## One prediction, two stars

We fitted a sinusoid to 205 red images from the Zwicky Transient Facility (ZTF) in 2018–20. We evaluated just the oscillating part at the times ESA’s Gaia measured the [known eclipsing binary](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=I/358/veb&Source=2077203143930285312) and the planet host, about 6.9 arcseconds apart.

| Gaia source | Paired visits in 2018–19 | Pearson correlation | Central 95% resampling range |
| --- | ---: | ---: | ---: |
| [Eclipsing binary](https://gea.esac.esa.int/data-server/data?ID=Gaia+DR4+2077203143930285312&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY_CCD&LINKING_PARAMETER=SOURCE_ID&DATA_MODEL=GAIA&FORMAT=csv) | 27 | +0.893 | +0.672 to +0.968 |
| [Kepler-136](https://gea.esac.esa.int/data-server/data?ID=Gaia+DR4+2077203178296653056&RETRIEVAL_TYPE=EPOCH_PHOTOMETRY_CCD&LINKING_PARAMETER=SOURCE_ID&DATA_MODEL=GAIA&FORMAT=csv) | 27 | −0.209 | −0.491 to +0.288 |

We averaged the [Gaia DR4 detector readings](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_photometry/ssec_dm_epoch_photometry_ccd.html) from AF2–9, requiring at least five finite samples per visit. We matched each binary visit to the nearest host visit within one minute. One of 28 binary visits lacked a qualifying match. The remaining pairs spanned 17 dates, with the two measurements always less than 1.55 seconds apart. The host provides a control for the same observing times. Its brightness and measurement errors differ from those of the binary.

This was a retrospective comparison across instruments. The team already knew the target, frequency band and earlier Gaia visit averages. Some dates overlap the ZTF observations. For the ranges above, 3,000 draws resampled Gaia dates and refitted the ZTF wave after flipping residual signs by observing date. These ranges depend on the model and the sample selection.

## Did the rhythm change?

We fitted the two intervals separately to [Palomar ZTF images from IRSA](https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS=296.46520456%2C42.59765446&ct=csv). Each fit allowed a different offset each year and a linear adjustment for image sharpness. We searched 2,001 frequencies from 5.846 to 5.850 cycles per day. The full sample contained 616 images on 615 UTC dates.

For the matched test, we paired early and late images on separate dates by seeing, limiting magnitude, time of year and UTC time. Tolerances were 0.15 arcsecond, 0.35 magnitude, 24 days and 1.5 hours. We maximized pair count, then minimized the sum of squared differences scaled by those tolerances. The 205 pairs cover 410 dates. The fitted frequencies were 5.848158 and 5.847786 cycles per day.

| ZTF fit | Early / late images | Later minus earlier, seconds per brightness cycle | Central 95% range, seconds |
| --- | ---: | ---: | ---: |
| All red images in the sample | 221 / 395 | +0.935 | +0.652 to +1.248 |
| Matched conditions | 205 / 205 | +0.940 | +0.632 to +1.278 |
| Alternating group A | 117 / 204 | +0.995 | +0.596 to +1.425 |
| Alternating group B | 104 / 191 | +0.935 | +0.540 to +1.344 |

The first two rows use 3,000 residual sign flips grouped by date. At three control positions rotated around the host, all three ranges included zero. Two noisier background subtraction methods gave changes close to zero in the initial subset. The green images were inconclusive.

A binary can eclipse twice per orbit. In an exploratory check we assigned each measurement to the nearer of two alternating predicted dips and refitted the groups separately. The assignments came from a fit to all the images in each interval and stayed fixed during 999 resamplings. The two groups cannot tell us which eclipse was which. After removing the dominant frequency band, the weaker features recovered an injected +0.93-second change to within 0.30 seconds in only 299 of 1,000 trials. Changing eclipse shape or imperfect separation of the two sources could shift a brightness minimum.

## What would resolve it?

A dense ZTF sequence from 15 November 2018 covered 3.29 hours. Changing the background model moved its fitted minimum by 16.36 minutes. In the 949 ZTF exposures we found from 2021–25 across all bands, no six-hour window contained more than four. A useful test would isolate the faint pair for several hours on multiple nights in both intervals, measuring both eclipse shapes and their central times.

The same issue affects interpretation of [Kepler timing variations](https://arxiv.org/abs/1710.10930). In a retrospective test, 608 overlapping shifts of each planet’s regular transit schedule into real out-of-transit light produced apparent timing cycles of 40.02 and 162.49 days. An [earlier study](https://arxiv.org/pdf/1301.5499#page=47) had already considered rapid brightness variability for the inner planet. The test shows how light contamination can mimic timing structure. Real gravitational effects could remain.

## Roles and evidence

Our team chose the target, date split and frequency band. Grok Bot helped find archival observations and produced a separate reduction of 923 ZTF images. Its fitted change was +0.807 seconds. All 597 observing dates overlapped the first sample. A separate calculation reproduced the matched frequencies and both Gaia correlations using the archived ZTF fluxes and ESA detector tables. These checks test the calculation and the source of the light. We did not benchmark search efficiency or measure the cost of discovery and reuse.

Run the [standard-library checker](check.py) from this directory with Python 3.

```sh
python3 -I check.py
```

[Gaia aggregates](gaia.csv) give centered sums of squares and the cross-product. The checker divides the cross-product by the geometric mean of the sums of squares. [ZTF fits](ztf.csv) give frequencies in cycles per day. The checker takes the difference of their reciprocals and converts days to seconds. The rows marked `cw`, `ccw` and `opposite` use the matched images at the three rotated positions. The tables report the resampling bounds. The checker does not refit pixels or regenerate the resampling trials.

To repeat the Gaia source comparison from detector readings, save the two ESA CSV links in the first table as `binary.csv` and `host.csv`, then run

```sh
python3 -I check.py --gaia binary.csv host.csv
```

The checker converts the visit times from TCB to TDB and evaluates the fixed prediction at each mean time. With *t* in days from barycentric Julian date 2459833 and *a* = 2π × 5.848158 × *t*, that prediction is 87.8889700657 cos(*a*) + 55.5401108784 sin(*a*). The time origin and extra digits specify the replay.

Data from ESA Gaia and the Gaia Data Processing and Analysis Consortium, ZTF at Palomar via NASA/IPAC IRSA, and NASA Kepler via MAST.
