# Two ESA archive nights provide no additional support for C024

| UTC night | Images | Calibrated coverage | Result |
| --- | --- | --- | --- |
| Tenerife OGS, 22 October 2022 | Four 30 s exposures | Prediction outside every image | Inconclusive |
| Tautenburg, 16 November 2025 | Four 35 s exposures | Prediction inside all four detectors | Weak combined score of 2.30 against a threshold of 6 |

We froze the [protocol](protocol.md), [eight forecasts](predictions.csv) and orbit code in revision `cbcad82` before examining pixels or calibration stars. These tests use the same [16-position orbit](../../nights/forecast.py) as the preceding DECam screen. No new measurement changed the orbit. Neither night supplies a limiting magnitude or rules out the association.

## Detector coverage

The [ESA NEO Coordination Centre image archive](https://neo.ssa.esa.int/en/image-database) supplied the FITS images. We used the UTC start and exposure duration in each header. For Tenerife, this agrees with the CADC index within a second. The separate EPOMJD field is one day later. The index and filenames support using the start times.

**Tenerife.** The pointing center and nominal 1.23″ per pixel scale suggested coverage. The headers lacked a full coordinate solution. We matched triangles of image peaks to [ESA Gaia DR3](https://www.cosmos.esa.int/web/gaia/data-release-3) stars propagated to each exposure. A cubic fit with 646–739 stars per frame gave a scale near 1.39″ per pixel and [predicted positions](registration.csv) about 435–440 pixels beyond the detector. Those distances are extrapolations.

For a separate [plate check](plate.csv), we split the stars by alternating brightness rank and fitted only one half. Affine and quadratic fits placed every prediction below row −430 on a detector starting at row 1. Among the held-out stars, 331–378 per image matched unused peaks within 1.5 pixels. Translating the predictions by 30 pixels left at most two such matches. The missing coverage is robust to these choices.

**Tautenburg.** Registration against 257–267 stars per frame gave median residuals of 0.138″–0.152″. The predicted positions lay 18–49 pixels from the nearest edge. Nonsidereal tracking stretched the expected profiles by about 5.9″. We smoothed along the tracking vector and combined the four images at common offsets from the predictions.

## The Tautenburg test

The [best joint score](trials.csv) was 2.2975 at 0.4″ west and 3.6″ south, near the edge of the 4″ search. Individual scores were 0.039, 1.750, 1.341 and 1.465. None reached the required 3. These scores use local robust scatter and are not calibrated Gaussian significances.

We applied the [prior stationary-source check](../../nights/protocol.md) using [1,024-pixel Pan-STARRS1 r, i and z reference stacks](references.csv) centered on the first forecast of each date. All three bands covered the selected Tautenburg positions and none reached the veto threshold. Of 288 comparison tracks, 136 lacked sufficient image coverage. Eight of the remaining 152 passed both brightness and reference checks. The [full comparisons](compared.csv) and [nightly decisions](decisions.csv) retain failures. Nearby tracks share pixels and backgrounds. The result gives no basis for a source identification.

## Where we looked

The [CADC moving-object image search](https://www1.cadc.hia.nrc-cnrc.gc.ca/en/ssois/documentation.html) used a three-arcminute allowance and no instrument filter from 1 December 2020 through 14 December 2026. Its 175 rows comprised 131 DECam, 12 Subaru HSC, 19 NEOSSat, four ALMA and nine ESA optical images. DECam and Subaru have separate investigations. ALMA is a different wavelength regime. We deprioritized NEOSSat’s short exposures given the [mission’s approximate sensitivity](https://www.asc-csa.gc.ca/eng/funding-programs/funding-opportunities/ao/2025-neossat-science-guest-observation-program-cycle-9.asp). One further Tautenburg entry at 02:14 UTC lacked a usable header or confirmed FITS attachment and stayed outside the test.

An [ESO archive metadata search](https://archive.eso.org/cms/eso-data/programmatic-access.html) returned 2,372 raw and 131 processed image records in the selected region. No optical or infrared center came within 1.67° of the interpolated geocentric track. The closest of 15 OmegaCAM pointings was 4.33° away. No VIRCAM rows were returned. This preliminary center-distance screen is limited to the queried records. It cannot certify the absence of images in other archives.

## Replay

From this directory, `python -IB check.py` uses only the standard library and saved tables. It checks the frozen hashes, calibration and plate summaries, score arithmetic, reference vetoes and control counts.

For a full replay use Python 3.12 with Astropy 8.0.3, NumPy 2.5.5, SciPy 1.18.1 and curl. Start with the metadata search, which requires network access and can change as archives update. The ESA and Gaia downloads and the PS1 cutouts are cached in `.raw/`. The fit uses [observatory coordinates](https://minorplanetcenter.net/iau/lists/ObsCodes.html) for J04 and 033.

```sh
python -B coverage.py
python -B positions.py --check
python -IB fetch.py
python -B measure.py --check
python -B plate.py --check
python -IB static.py --fetch
python -IB static.py --check
```
