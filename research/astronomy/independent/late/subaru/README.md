# Which Subaru images might contain C024?

**Four exposures in field 3225 are the best leads.** On 15 December 2026 we checked 12 HSC-r2 exposures from 8–9 November 2021 against the fixed 16-position orbit. The public metadata could not establish which detector, if any, covered the predicted positions. We did not inspect Subaru pixels or source detections. No new astrometry follows from this screen.

| HSC field label | Visits | Estimated distance from field center | Interpretation |
| --- | ---: | ---: | --- |
| 3225 | 4 | 22.7–26.7′ | Inside the nominal field radius |
| 3325 | 4 | 46.5–50.0′ | Near the outer edge, nominally outside |
| 3324 | 4 | 58.2–60.9′ | Well beyond the nominal field radius |

The four 3225 exposure identifiers are `HSCA27337600`, `HSCA27357000`, `HSCA27399400` and `HSCA27418800`. These identify visits in the search index. The ending digits do not identify the detector containing C024.

## What the public index shows

We used [the 12 preselected rows](../../deep/subaru.csv), the [frozen orbit](../../nights/forecast.py), [trajectory propagation](../../trajectory.py) and Subaru observatory code T09. We treated the listed MJD as the start and added half the 60-second exposure. These are assumed midpoints pending header verification. Some successive timestamps differ by only 61 seconds, shorter than expected given [HSC readout overhead](https://subarutelescope.org/Instruments/HSC/parameters.html). The formal axes exclude timing and calibration uncertainties.

All 12 [midpoint predictions](fields.csv) returned the corresponding exposure in individual [CADC Solar System Object Image Search](https://www.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/en/ssois/documentation.html) fixed-position queries. We requested detector and pixel resolution. Each returned −9999 for the extension and both pixel coordinates. Public field membership cannot resolve the roughly 12″ and 53″ [inter-chip gaps](https://subarutelescope.org/Instruments/HSC/parameters.html) in the [104-chip science mosaic](https://subarutelescope.org/Instruments/HSC/ccd.html).

We probed the field index on the east–west and north–south axes through the mean forecast (47.609357°, 13.431382°). The [21 offset lookups](samples.csv) bracket transitions between a returned exposure (1) and an absent exposure (0). Each axis uses small-angle offsets in arcminutes with east scaled by cosine of the mean declination. Assuming the index footprint has symmetric boundaries about its pointing along both axes, we averaged the opposing boundary brackets. The [resulting ranges](geometry.csv) give the minimum and maximum distances from each forecast to that rectangle of possible centers, all in arcminutes. They describe the sampled index geometry. They are conditional on symmetry and do not capture indexing errors or true detector outlines.

For example, field 3324 matched both 90′ south and 1′ north of our reference point. This span exceeds HSC's nominal 90′ diameter. The distance estimates rank leads, with no definitive inclusion or exclusion at detector level.

## Archive access

The [Subaru instrument page](https://subarutelescope.org/Instruments/HSC/) points to [SMOKA](https://smoka.nao.ac.jp/HSCsearch.jsp) for raw HSC searches. The SMOKA server did not accept our connection. [STARS](https://stars.naoj.org/) and the [observing-log mirror](https://hscobslog.naoj.org/obslog/session/new) presented login forms. The [HSC release site](https://hsc-release.mtk.nao.ac.jp/doc/index.php/data/) and [HSC Legacy Archive](https://hscla.mtk.nao.ac.jp/doc/data-access-hscla2020/) require accounts. The [JVO portal](https://jvo.nao.ac.jp/index-e.html) advertises Suprime-Cam products, a different camera. We found no verified anonymous path to these particular HSC detector headers or images. No account or access request was submitted.

## Reproduction

Use Python 3.12 with the [existing orbit dependencies](../../c024/README.md). The first two commands check the forecast and geometry locally. The last two use curl to refresh the public metadata and overwrite the derived CSVs. The archive index may change.

```sh
python3.12 -IB screen.py
python3.12 -IB geometry.py
python3.12 -IB screen.py --archive
python3.12 -IB geometry.py --archive
```
