# Two more nights support the proposed C024 track

**The frozen forecast passed on both nights.** We found a source near the predicted position of OpenRSI Astronomy’s C024 in Canada–France–Hawaii Telescope images from July 2014 and February 2016. Neither night entered the fit. The earlier image would extend the proposed observing span from about 1,081 to 1,570 days. Identification still needs an independent reduction and a check against previously known objects.

We saved the [test rules](protocol.md), [predictions](predictions.csv) and orbit code in revision `a39d29a` before opening new pixels or catalog sources. The fit includes [nine original observations and three proposed DECam positions](../../followup/README.md). These are independent telescope data. The test uses a particular orbit to select where to look.

## What appeared in the images

| UTC night | Band | Frames scoring at least 4 | Median score at peak | Offset east, north | Reference peak | Shifted windows as strong before / after reference check |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2014-07-27 | g | 5 of 6 | 6.229 | −0.2″, −0.4″ | 0.141 | 21 / 0 of 199 |
| 2016-02-02 | r | 7 of 7 | 9.822 | +0.2″, 0.0″ | 0.441 | 7 / 0 of 230 |

The [per-exposure scores](scores.csv) measure smoothed brightness in units of local robust scatter. They are not Gaussian significance levels. We took the strongest median score inside each frozen radius, then checked for light at the same sky position on 24 October 2019. Every [shifted comparison](controls.csv) as strong and persistent as the target also had a reference peak above the veto threshold. Neither target did. The comparison windows share exposures. Zero surviving controls cannot establish a false-positive probability.

All 13 science images and six reference cutouts passed [registration](registration.csv) against 18 to 30 Gaia DR3 stars each. The median residual per image ranged from 0.017″ to 0.103″. The science data have 180-second exposures. Three later, 60-second broad gri exposures provided the reference for each field on different detectors. A blank reference leaves open faint or variable background sources, especially with different bandpasses and depths.

## Motion after opening the images

We then fit [individual centroids](centroids.csv) at a single fixed sky patch per night. Each circular Gaussian used the median width of nearby unsaturated stellar profiles. A straight line through the measured positions gives the following changes over each sequence. This exploratory check did not affect the frozen decision.

| Night | Predicted east, north | Measured east, north | After subtracting local stellar drift |
| --- | ---: | ---: | ---: |
| July 2014 | +0.280″, +0.012″ | +0.221″, +0.091″ | +0.238″, +0.130″ |
| February 2016 | +0.427″, +0.252″ | +0.646″, +0.465″ | +0.580″, +0.418″ |

Both sources shift eastward. The motion is small compared with the image blur. The last February exposure strongly affects the slope. Omitting it gives +0.355″ east and +0.321″ north over the original interval. The local drift estimates use 11 and 15 shared stars, respectively. These bright stars do not reproduce the target’s centroid noise.

Mean position errors relative to the twelve-position forecast were 0.377″ and 0.105″. The original nine-position orbit would have placed the object about 78.4″ and 54.8″ away, with formal major axes of about 206″ and 136″. Only the extended prediction was searched. This comparison illustrates how much the earlier DECam measurements narrowed the forecast. It cannot rule out other solutions.

## Archive coverage

The [CFHT archive](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/cfht/index.html) query returned 21,264 processed MegaPrime images with exposures of at least five seconds in the selected sky and date range. We compared pointing centers with interpolated tracks, then checked [nominal detector boundaries](cfht.csv) at exact midpoints for the nearby fields. The table uses full chip dimensions. The frozen table further restricts the active imaging area and edge clearance. Two of 15 C024 exposures failed that cut. All 12 nearby C023 pointings missed the nominal detector rectangles by at least 900 pixels. One had public detector transforms but restricted pixels. The C023 fit uses the 14 archive positions and three [catalog matches](../../c023/matches.csv) at 0.15″ each, excluding G37.

The [CADC moving-object image search](https://www1.cadc.hia.nrc-cnrc.gc.ca/en/ssois/documentation.html) returned [30 additional Subaru fields for C023 and 20 for C024](subaru.csv) after excluding prior UTC dates. We used rounded original-only elements and a six-arcminute search allowance for metadata. No returned row identified a specific detector. The [HSC Legacy Archive](https://hscla.mtk.nao.ac.jp/doc/data-access-hscla2020/) requires registration. We have no Subaru pixel result. This screen does not exhaust either archive.

## Reproduce

From this directory, the first three commands install the pinned packages and replay the stored evidence without downloading images. The remaining commands retrieve roughly 230 MB of public data and repeat the measurements. The archive index can change over time.

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python astropy==8.0.3 numpy==2.5.5 scipy==1.18.1
.venv/bin/python -B check.py
.venv/bin/python -B fetch.py
.venv/bin/python -B predictions.py --check
.venv/bin/python -B measure.py --check
.venv/bin/python -B motion.py --check
.venv/bin/python -B coverage.py --check
```

[fetch.py](fetch.py) uses the [CADC Direct Data Service](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/doc/data/) for processed headers and individual CCDs from CFHT MegaPrime runs 14AH42, 15BH30 and 19BH05. The astrometry uses [ESA Gaia DR3](https://www.cosmos.esa.int/web/gaia/data-release-3) from the Gaia Data Processing and Analysis Consortium. [check.py](check.py) verifies the frozen file hashes, rechecks the counts and evaluates the two orbits against the saved centroids. [coverage.py](coverage.py) reruns the separate metadata search. The raw images and star catalogs stay local.
