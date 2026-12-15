# C024 comparison with known objects

On 15 December 2026, [SkyBoT](https://ssp.imcce.fr/webservices/skybot/api/conesearch/) returned 40 catalog rows across seven fields. The closest nominal position was **28.212″ away**, for minor planet 529308 on 10 August 2018. None of the returned nominal positions coincided with the measured source.

A second run returned 41 rows. Only the 6 October 2018 field changed. Its count rose from two to three and the nearest object, 315416, shifted from 216.358″ to 216.324″ with quoted error changing from 0.877″ to 0.258″. The saved CSV retains the first results. Both runs gave the same closest separation across the seven fields.

For each [supported UTC date](../nights.csv) we used the first [Gaia-registered measurement](../registration/astrometry.csv), its [exposure midpoint](../predictions.csv) and observatory W84. On 12 October 2018 this selected 782796. We used a 0.1° radius and disabled the position-error filter with `-filter=0`. The [summary](summary.csv) includes the query URLs, returned counts and nearest object for each night.

Two objects had a quoted position error larger than their separation from the measurement. On 10 August 2018, 2020 HG71 was 260.579″ away with 3,421″ error. On 6 September 2018, 2022 QS137 was 206.001″ away with 5,685.050″ error. The `error_ge_distance` column counts such rows, including ties. These large uncertainties give no positive identification. The search cannot exclude poorly determined orbits, objects with nominal positions outside the cone or unlinked observations. It does not establish a discovery.

Run `python3.12 -IB run.py --check` here with curl to compare the live responses with the saved summary. An exact comparison can fail as the live responses change, as happened on the second run.
