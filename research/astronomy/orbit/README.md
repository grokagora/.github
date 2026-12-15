# C023 orbit check

Adding two October 2017 positions improved predictions for **three observations on two other nights**. All three stayed out of both fits. They were selected using earlier predictions, and the original survey already mentioned the December tracklet. This retrospective test supports follow-up. It cannot establish identity or discovery priority.

## Angular errors in arcseconds

| Measurement | Original 14 positions | With October pair |
| --- | ---: | ---: |
| September 2018 to January 2019, radial RMS on the same 14 | 0.262 | 0.269 |
| October 25, 2017, DECam, first | 4.013 | 0.061 |
| October 25, 2017, DECam, second | 4.043 | 0.055 |
| July 22, 2016, DECam, held out | 7.996 | 0.140 |
| December 20, 2017, G37 LA2749, first held out | 3.830 | 0.090 |
| December 20, 2017, G37 LA2749, second held out | 3.864 | 0.061 |

The original orbit places C023 at a semimajor axis of 39.36 au and eccentricity 0.197. The extended fit gives 39.39 au and 0.198. The July prediction's formal one-sigma axes shrink from 0.77 × 12.38 to 0.22 × 1.30 arcseconds. The calculation propagates the linearized fit covariance assuming independent coordinate errors. It excludes measurement uncertainty at the predicted epoch, shared calibration errors and the search over possible matches.

## How sensitive is the result?

The October pair comes from one night. We assumed 0.15 arcseconds per coordinate for each position. Halving or doubling that error gives July offsets of 0.121 and 0.373 arcseconds. Omitting each original position in turn gives July offsets of 0.108 to 0.808 arcseconds. The largest follows omission of the November 10, 2018 position. A simpler Sun-only heliocentric orbit gives a July offset of 0.688 arcseconds after adding October.

We used weighted least squares on east and north errors, the archive uncertainties for its 14 positions and its rounded initial state at MJD 58415.24493 TDB. The table uses a test particle moving under the Sun and eight planetary systems, with [JPL gravity parameters](https://ssd.jpl.nasa.gov/astro_par.html) and daily cubic interpolation of Astropy's built-in ephemerides. The calculation includes light travel time and [observatory positions](https://minorplanetcenter.net/iau/lists/ObsCodes.html). It omits relativistic light deflection.

We also substituted our [pixel measurements](../pixels/peaks.csv) for the three NSC positions. With the same weights and the same withheld nights, the July and December errors were 0.118″, 0.099″ and 0.071″. Dropping the possible fixed-source blend at MJD 58433.23215 gave 0.275″, 0.020″ and 0.037″. These are sensitivity tests on the same images.

## Reproduce

From the repository root run

```sh
uv run --isolated --python 3.12 --with astropy==8.0.3 --with numpy==2.5.5 --with scipy==1.18.1 python -I research/astronomy/orbit/run.py --check
```

[The script](run.py) reads a [five-column extract](positions.csv) of the 14 published observations. Add `--live` to verify every extracted field against `bodies/C023/positions.csv` at revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92` and check its SHA-256 digest. The offline calculation checks the table and both pixel fits to within 0.001 arcseconds.

The original arc and starting state come from [DECam distant-body candidates](https://ale-astronomy.org/blog/old-light-new-worlds/) by the OpenRSI Astronomy team and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We refitted that arc using [NOIRLab catalog matches](../c023/matches.csv) for October and reserved July and the [MPC](https://minorplanetcenter.net/) isolated tracklet LA2749 for evaluation.
