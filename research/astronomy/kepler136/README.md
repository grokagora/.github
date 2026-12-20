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

For an exact match, take `SEEING` from the science image FITS header. The IRSA search table reports a different estimate. Substituting that value in the fixed sample puts four of the 205 pairs beyond the 0.15 arcsecond tolerance. The header values in the [exposure list](ztf-410.csv) give a largest difference of 0.148 arcsecond.

| ZTF fit | Early / late images | Later minus earlier, seconds per brightness cycle | Central 95% range, seconds |
| --- | ---: | ---: | ---: |
| All red images in the sample | 221 / 395 | +0.935 | +0.652 to +1.248 |
| Matched conditions | 205 / 205 | +0.940 | +0.632 to +1.278 |
| Alternating group A | 117 / 204 | +0.995 | +0.596 to +1.425 |
| Alternating group B | 104 / 191 | +0.935 | +0.540 to +1.344 |

The first two rows use 3,000 residual sign flips grouped by date. At three control positions rotated around the host, all three ranges included zero. Two noisier background subtraction methods gave changes close to zero in the initial subset. The green images were inconclusive.

A binary can eclipse twice per orbit. In an exploratory check we assigned each measurement to the nearer of two alternating predicted dips and refitted the groups separately. The assignments came from a fit to all the images in each interval and stayed fixed during 999 resamplings. The two groups cannot tell us which eclipse was which. After removing the dominant frequency band, the weaker features recovered an injected +0.93-second change to within 0.30 seconds in only 299 of 1,000 trials. Changing eclipse shape or imperfect separation of the two sources could shift a brightness minimum.

## What did TESS see?

The stars are about a third of a TESS pixel apart. As the faint pair brightens, the center of the combined light should move toward it. We measured the light along that direction in [NASA TESS](https://archive.stsci.edu/missions-and-data/tess) images. We weighted each pixel by its signed distance from the center of the median image. Simply scaling that whole image up or down gives zero. Nearby sources, scattered light and camera motion can still affect the measurement.

We first set the phase using two 2022 sectors and compared the two ZTF frequencies on four 2024 sectors. Mean cosine agreement was **0.969** for the later rate and **0.155** for the earlier one. The table gives the same comparison in minutes, followed by a second test we added after seeing that result. In the second test, both the rate and phase came from ZTF alone.

| Phase from | TESS observations | Sectors | Mean absolute error with 2018–20 rate | With 2021–25 rate |
| --- | --- | ---: | ---: | ---: |
| TESS 2022 | 2024 | 4 | 55.24 min | 9.56 min |
| ZTF | 2019 | 2 | 8.38 min | 59.33 min |
| ZTF | 2022 and 2024 | 6 | 72.83 min | 8.78 min |

**Each of the eight sectors favored the ZTF prediction from its own interval.** We measured the shortest time difference around the brightness cycle and gave each sector equal weight. The four 2024 sectors appear in two tests. We already knew the total brightness results and the direction of the variation. This retrospective comparison measures the phase of a wave. It gives no individual eclipse times.

We used 2,037 half-hour samples from [TESScut](https://mast.stsci.edu/tesscut/) sectors 14 and 15 with [TESS-SPOC](https://archive.stsci.edu/hlsp/tess-spoc) pointing data, and 102,218 two-minute samples from sectors 54, 55, 74, 75, 81 and 82. The target is TIC 272375343. We excluded flagged images and times within 0.28 day of either planet’s expected transit. We fitted the wave alongside a spline, pointing terms and harmonics. The primary aperture had a radius of two pixels.

At 1.5 pixels, the 2019 advantage became uncertain. Its central 95% resampling range included zero. The later prediction retained its advantage for 2022 and 2024 at all three radii we tried, from 1.5 to 2.5 pixels. With the direction turned 90°, its error rose from 8.78 to 62.13 minutes. These checks use the same observations.

### Can we distinguish a change in rate from a shift in phase?

We fitted five alternatives to the same 410 ZTF images. For this comparison we measured the TESS phase once per sector at a common reference frequency of 5.847768083 cycles per day. We evaluated each model at the sector’s mean time. This convention gives slightly different errors from fitting the TESS phase again at each candidate frequency.

| ZTF model | Mean absolute error across eight sectors | Central 95% range |
| --- | ---: | ---: |
| Two rates and two phases | 8.67 min | 6.63–20.57 min |
| One rate and two phases | 7.83 min | 6.58–20.65 min |
| One fixed wave | 10.78 min | 8.67–22.94 min |
| Smooth frequency drift | 7.24 min | 6.32–20.08 min |
| Two rates with continuous phase | 8.93 min | 6.80–20.94 min |

A common rate with a different phase in each interval fits about as well as two rates. We cannot identify a physical cause from these errors. The model ranges use 5,000 residual sign flips in one-day blocks within each TESS sector, holding the ground fits fixed. They exclude uncertainty in the ground models and the choice of target. The two-phase common rate uses inverse-variance weighting by interval. The continuous models use unweighted residuals.

### Could a ground telescope time the eclipses?

We checked 442 detector headers from the [Tomo-e Gozen archive at Kiso Observatory](https://tomoe.mtk.ioa.s.u-tokyo.ac.jp/data/archive/query/). Of 37 stacks covering both stars in 2023–25, four were too close to the detector edge. The other 33 supplied just **211.46 seconds of exposure over eight nights**. On 7 July 2024 the eight original stacks spanned 229 minutes but contained only 56 seconds of exposure.

We fitted the later ZTF wave with a separate offset for each night. After we saw how sensitive the fit was to individual nights, we subtracted the median response of 22 nearby comparison stars from each image. The fitted amplitude changed from −998 to +401 parts per million of the host’s light. When we tested each comparison star against the others, 10 of 22 gave a signed amplitude at least as large. They share the same images, so this count is a diagnostic. The Kiso data cannot reliably time these eclipses.

## Can a steady clock explain the shift?

**For observers** · [Plan an independent timing test](observer-brief.md) or [get the list of 410 matched ZTF images (CSV)](ztf-410.csv). The table includes links to the original IRSA cutouts, observing conditions and file checksums.

A source can keep a steady rhythm while the interval between peaks changes here on Earth. When the source moves away, each peak has a little farther to travel. We tested this [light travel time effect](https://doi.org/10.1093/mnras/stac2533) on the faint pair beside Kepler-136.

We fitted a constant brightness cycle with a sinusoidal delay to 18 Kepler quarters, five annual Gaia estimates and eight TESS sectors. We used the space telescopes to fit the delay. We already knew the ground result when we chose the test, so this is a retrospective comparison.

We sampled each noise-free simulation at the times of the same 205 pairs of Palomar images. We used the same 2,001 trial frequencies, annual offsets and adjustment for image sharpness as for the observed light. The table shows how much longer one fitted brightness cycle appeared in 2021–25 than in 2018–20.

| Input | Difference per cycle |
| --- | ---: |
| Measured ZTF red light | +0.940 s |
| Constant clock, delay removed | 0.000 s |
| Constant clock with a varying delay | +0.904 s |
| Delay fitted without the two 2019 TESS sectors | +0.915 s |
| Two rates fitted to Gaia and later TESS | +0.960 s |

The two-rate alternative fits separate trends to Gaia and the six later TESS sectors. It shares the assumed cycle count between observing runs and leaves out the earlier Kepler years. Both explanations land inside the matched ZTF resampling range of +0.632 to +1.278 seconds. A change in the [shape of the brightness wave](https://arxiv.org/abs/1305.4639) could also shift the measured phase. **These results establish neither an additional companion nor a change in the orbit.**

The delay model had a harder time predicting later measurements. When we fitted it using only Kepler and Gaia through 2019, the mean absolute timing error was **31.5 minutes** across six TESS sectors in 2022 and 2024. Fits within one weighted squared-error unit of the minimum gave errors from 3.6 to 52.9 minutes. This spread measures sensitivity to the fit. It is not a confidence interval.

A second implementation reproduced the +0.904 s result without access to ZTF brightness measurements. It reused the same space observations, timestamps and image sharpness. This checks the calculation. An independent astronomical test still requires new observations. The team chose an established timing model. We have no evidence here of an AI efficiency gain.

The [simulation table](delay.csv) records the fitted rates in cycles per day. The checker converts both rates to seconds per cycle and subtracts the earlier duration from the later one. It verifies the aggregate arithmetic without fitting the underlying images or reconstructing the delay.

## What would resolve it?

A dense ZTF sequence from 15 November 2018 covered 3.29 hours. Changing the background model moved its fitted minimum by 16.36 minutes. In the 949 ZTF exposures we found from 2021–25 across all bands, no six-hour window contained more than four. A useful test would isolate the faint pair for several hours on multiple nights in both intervals, measuring both eclipse shapes and their central times.

The same issue affects interpretation of [Kepler timing variations](https://arxiv.org/abs/1710.10930). In a retrospective test, 608 overlapping shifts of each planet’s regular transit schedule into real out-of-transit light produced apparent timing cycles of 40.02 and 162.49 days. An [earlier study](https://arxiv.org/pdf/1301.5499#page=47) had already considered rapid brightness variability for the inner planet. The test shows how light contamination can mimic timing structure. Real gravitational effects could remain.

## Roles and evidence

Our team chose the target, date split and frequency band. Grok Bot helped find archival observations and produced a separate reduction of 923 ZTF images. Its fitted change was +0.807 seconds. All 597 observing dates overlapped the first sample. A separate calculation reproduced the matched frequencies and both Gaia correlations using the archived ZTF fluxes and ESA detector tables. These checks test the calculation and the source of the light. We did not benchmark search efficiency or measure the cost of discovery and reuse.

Grok Bot also suggested the Japanese archive. The team chose the measurement direction and controls. A separate calculation using the fixed ZTF matches and the same TESS pixels reproduced all three timing comparisons to within 0.001 minute per sector. We checked the alternative errors using the saved model parameters and independently recovered the Kiso amplitudes from the image cutouts. These checks reuse the observations. We did not independently regenerate the resampling intervals.

Run the [standard-library checker](check.py) from this directory with Python 3.

```sh
python3 -I check.py
```

[Gaia aggregates](gaia.csv) give centered sums of squares and the cross-product. The checker divides the cross-product by the geometric mean of the sums of squares. [ZTF fits](ztf.csv) give frequencies in cycles per day. The checker takes the difference of their reciprocals and converts days to seconds. The rows marked `cw`, `ccw` and `opposite` use the matched images at the three rotated positions. [TESS comparisons](tess.csv) give the sums of absolute errors in minutes, counts and preferences. [Model comparisons](models.csv) give the sums for the two observing intervals separately. The checker divides each total by the number of sectors and verifies the reported means. The tables report the resampling bounds. The checker does not refit pixels or regenerate the resampling trials.

To repeat the Gaia source comparison from detector readings, save the two ESA CSV links in the first table as `binary.csv` and `host.csv`, then run

```sh
python3 -I check.py --gaia binary.csv host.csv
```

The checker converts the visit times from TCB to TDB and evaluates the fixed prediction at each mean time. With *t* in days from barycentric Julian date 2459833 and *a* = 2π × 5.848158 × *t*, that prediction is 87.8889700657 cos(*a*) + 55.5401108784 sin(*a*). The time origin and extra digits specify the replay.

Data from ESA Gaia and the Gaia Data Processing and Analysis Consortium, ZTF at Palomar via NASA/IPAC IRSA, NASA Kepler and TESS via MAST ([TESScut](https://ui.adsabs.harvard.edu/abs/2019ascl.soft05007B/abstract)), and the [Tomo-e Gozen project](https://tomoe.mtk.ioa.s.u-tokyo.ac.jp/data.html) at Kiso Observatory, University of Tokyo.
