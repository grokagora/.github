# Earlier images support C024 and rule out a tempting match for C224

**[Follow-up measurements](../independent/README.md)** · Four additional nights from CFHT and DECam support the proposed C024 path. Identification remains open.

We found three peaks consistent with **C024** on two earlier nights. If the association holds, the observed span grows from 385 to 1,081 days. The brightest apparent match for **C224** recurs at the same sky position a year later. We reject it as evidence of motion. Neither result establishes a discovery.

## How we chose the fields

We screened the [OpenRSI Astronomy DECam release](https://huggingface.co/datasets?search=decam-tno-candidates) dated 3 December 2026, revision `8a4843a7ce89b6bf69aca327899eda2b490d9e92`. Its “seen once in another archive” class contains 15 leads. Excluding [C023](../c023/README.md) left 14. We also inspected coverage for bright short-arc leads, but kept this comparison within the original evidence class.

We used the earliest time in each object's `positions.csv`. We screened rows in `decam_coverage.csv` with no reported detection, more than a day before that time and before 2020. A starting frame needed an expected signal-to-noise ratio of at least five, a quoted position uncertainty no larger than 35″ and a pointing offset below 1°. These exploratory cuts favor detectable objects away from camera edges. Only [two leads](shortlist.csv) passed. Their scientific value prompted a wider search around the C024 path after the initial screen.

The [shortlist](shortlist.csv) and [nine original C024 positions](c024.csv) are extracts from the OpenRSI Astronomy team and contributors under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The full release retains the evidence notes and uncertainties.

## C024

| UTC date | DECam exposure | Band | RA in degrees | Dec in degrees | Peak / scatter |
| --- | ---: | --- | ---: | ---: | ---: |
| 2015-11-28 | 497114 | z | 35.917496 | 10.352187 | 5.68 |
| 2015-11-28 | 497124 | z | 35.917171 | 10.352098 | 6.88 |
| 2016-07-24 | 554309 | z | 39.226278 | 11.481598 | 5.32 |

We started with exposure 554309. A peak 9.18″ from the original orbit prediction was close to the long axis of its uncertainty ellipse and absent at comparable brightness on two later nights. Including this point shifted the November 2015 prediction roughly 51″ west and 15″ south. That brought a second night within reach. Exposure 497124 had failed the initial cuts. Exposure 497114 came from the [Legacy Surveys exposure list](https://www.legacysurvey.org/viewer/exposures/?ra=35.931775&dec=10.356367&layer=ls-dr10) and was absent from the coverage table.

Across 23.57 minutes the two 2015 peaks move 1.152″ west and 0.318″ south. The orbit through the nine release measurements and July 2016 predicts 1.069″ west and 0.320″ south. The motion vectors differ by 0.083″. The predicted positions miss the individual peaks by 0.740″ and 0.658″, with formal major and minor uncertainty axes of 5.21″ and 0.19″.

The [orbit fits](residuals.csv) use the [Sun and planetary model](../orbit/run.py), the release's C024 epoch and initial state, and an assumed uncertainty of 0.20″ per coordinate for each new measurement. The fit through the nine originals and November 2015 misses the excluded July 2016 peak by 1.48″. Using all twelve positions leaves offsets of 0.078″, 0.055″ and 0.187″ for the three proposed matches. The table gives angular separations and the root mean square separation for the original nine in arcseconds. The omitted dates guided the search, so these checks are retrospective.

## C224

The 29 December 2014 r and g images 392838 and 392841 show strong peaks within 1″ of the predictions. On 13 January 2016, exposures 510908 and 510909 show the same peaks just 0.111″ and 0.145″ away in the respective bands. This is consistent with contamination by a fixed source. An underlying moving source could still be blended.

## Controls and limitations

We retrieved calibrated version 1 [DECam cutouts](https://datalab.noirlab.edu/docs/manual/UsingAstroDataLab/DataAccessInterfaces/SimpleImageAccessSIA/SimpleImageAccessSIA.html) from NSF NOIRLab. The exact exposures, cutout centers and archive extensions are in [reduce.py](reduce.py). We smoothed each image with a Gaussian using the seeing in its header and divided the median-subtracted result by 1.4826 times its median absolute deviation. We took the maximum within four pixels of each inspection center, then fit a Gaussian and constant sky on the original pixels for central peaks scoring at least four.

We repeated those measurements at 168 positions on a 4″ grid around each target. Two shifted locations matched the weaker November score in both images. Seven matched the July score. None survived a requirement for scores below four in both comparison images, 768872 and 768873 for November, 783868 and 790950 for July. C224 had zero shifts as bright in both images but failed the same comparison test. [All scores](peaks.csv) are available. Centers were chosen after inspecting the fields. These controls describe local confusion and do not account for the original search area, correlated noise or all trials.

On 15 December 2026 the [JPL identification service](https://ssd-api.jpl.nasa.gov/doc/sb_ident.html) returned no matching TNOs or Centaurs in ±0.1° boxes around the first position on each search night from W84. Other object classes, uncertain orbits and unlinked observations remain possible. The NSC DR2 query service reported exhausted database connections during the search. No catalog non-detection is inferred. The proposed link still needs independent astrometry and checks against current designations.

## Could another catalog object explain the peaks?

We also searched [SkyBoT](https://ssp.imcce.fr/webservices/skybot/api/conesearch/) within 0.1° of each measured position at the exposure midpoint from observatory W84. We disabled the default position-error filter to include poorly known orbits. The links repeat the queries. Contents may change as the catalog is updated.

| Exposure | Objects returned | Nearest predicted object | Separation |
| ---: | ---: | --- | ---: |
| [497114](https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2457354.60128978&-ra=35.917496274&-dec=10.352186810&-rd=0.1&-loc=W84&-mime=text&-output=basic&-filter=0) | 5 | 2015 VJ116 | 161.797″ |
| [497124](https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2457354.61765499&-ra=35.917170901&-dec=10.352098449&-rd=0.1&-loc=W84&-mime=text&-output=basic&-filter=0) | 5 | 2015 VJ116 | 166.102″ |
| [554309](https://ssp.imcce.fr/webservices/skybot/api/conesearch.php?-ep=2457593.92083630&-ra=39.226278400&-dec=11.481598216&-rd=0.1&-loc=W84&-mime=text&-output=basic&-filter=0) | 10 | 2008 TQ113 | 32.435″ |

No nominal position coincides with a peak. In the July field SkyBoT also returned 2021 VN111 at 85.533″ with a reported positional error much larger than the search radius. A catalog of nominal positions cannot rule out every alternative. This screen does not replace independent astrometry or establish a new object.

## Reproduction

Run in this directory with Python 3.12, NumPy 2.5.5, Astropy 8.0.3 and SciPy 1.18.1. The first command checks the saved measurements and fits offline. The remaining commands need curl and network access. The optional final command uses the public Data Lab client setting described in the [C023 instructions](../c023/README.md).

```sh
python3.12 -IB run.py --check
python3.12 -IB shortlist.py
python3.12 -IB reduce.py
python3.12 -IB catalogs.py
python3.12 -IB catalogs.py --nsc
```

The Blanco 4 m telescope at Cerro Tololo Inter-American Observatory collected the images. The Dark Energy Survey collaboration built DECam. See the [Legacy Surveys acknowledgments](https://www.legacysurvey.org/acknowledgment/).
