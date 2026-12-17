# When did each Apollo station lose sunlight?

The [global catalog](../moons.csv) labels an eclipse by the shadow across the entire Moon. A site can lose all direct sunlight even during a globally partial eclipse. This calculation uses no seismic data. It supports interpretation after the [retrieval test](../protocol.md) and leaves its labels unchanged.

On **June 4, 1974**, a globally partial eclipse, Earth completely covered the solar disk at all three search sites. The time in complete geometric shadow varied by over half an hour.

| PSE site | 50% covered on entry, UTC | 100% covered from, UTC | 100% covered until, UTC | 50% covered on exit, UTC | Minutes fully covered |
| --- | --- | --- | --- | --- | ---: |
| Apollo 14 | 20:31:39 | 21:15:43 | 22:53:54 | 23:38:00 | 98.2 |
| Apollo 15 | 20:30:34 | 21:07:21 | 23:20:50 | 23:57:39 | 133.5 |
| Apollo 16 | 20:50:10 | 21:34:41 | 23:11:02 | 23:55:35 | 96.4 |

On July 26, 1972 the Sun disappeared at Apollo 14 and 16 but reached only 83.7% coverage at Apollo 15. On January 18, 1973, a globally penumbral eclipse, Apollo 15 reached 54.9% coverage. On July 15, 1973 none of the four sites saw any part of the solar disk covered.

The [level horizon](horizon.md), [terrain profiles](terrain.md) and [fit to a 1971 photograph](register.md) address the separate question of local sunrise.

## Files

* [contacts.csv](contacts.csv) lists 16 eclipses at S12, S14, S15 and S16. The date and type refer to NASA's global event. T means total, P partial, N penumbral. Times give local first and last disk contact, both 50% crossings, entry and exit from complete occultation, and a time of maximum coverage. During complete occultation the peak time is one representative instant near closest alignment. Blanks mean the corresponding level was never reached. A zero in `deployed` marks a calculation for a location before installation. A one does not guarantee telemetry.
* [curves.csv](curves.csv) gives the fraction of solar disk area covered at one-minute intervals from four hours before to four hours after the nearest whole hour to global maximum. A value of one means complete geometric coverage. The timestamps are UTC at the Moon. Comparing them with ground-received telemetry requires accounting for clock conventions and about 1.3 seconds of signal travel time.

## Geometry

The [LROC target table](https://www.lroc.asu.edu/data/support/downloads/2016_LROC_Coordinates_of_Human_Features.pdf) gives PSE locations in the mean Earth/polar axis system. The model uses planetocentric latitude, east longitude and height above a 1,737.4 km radius. The [NAIF lunar frame kernel](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/fk/satellites/moon_de440_250416.tf) supplies the DE440 principal-axis rotation into the ME421-aligned system. The script pins the DE440s ephemeris, lunar orientation, body radii and time kernels by SHA-256 from the [JPL NAIF archive](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/). For 1971 it uses the [USNO pre-leap-second UTC model](https://maia.usno.navy.mil/ser7/tai-utc.dat).

For each site, [SPKCPO](https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/FORTRAN/spicelib/spkcpo.html) gives positions of the Sun and Earth at converged light times in J2000, with no stellar aberration. The Sun has a radius of 695,700 km. Earth is an oblate spheroid with equatorial and polar radii of 6,378.1366 and 6,356.7519 km. Its pole comes from IAU_EARTH at light passage. The projected Earth limb is a conic on the tangent plane centered on the Sun. The code splits the solar disk at limb intersections and integrates the covered part with Gauss–Legendre quadrature. It solves contact times separately from the one-minute samples.

Times are rounded to the nearest second for reproducibility. Physical darkness and heating also depend on Earth's atmosphere, refraction, solar limb darkening and local conditions. Thermal or seismic responses can lag. The model omits these effects and uses the geometric projected area as its observable.

## Historical cross-check

The [August 7, 1971 ALSEP status report, p. 155 of the PDF](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=155) describes Apollo 12 experiencing the cooling first on August 6, with the other two sites following roughly eight minutes later. Our 50% ingress times are 17:49:05 at S12, 17:51:57 at S14 and 17:59:44 at S15 UTC. This agrees on which site came first. The modeled delays from S12 are 2 minutes 52 seconds and 10 minutes 39 seconds. The report gives no 50% criterion, so it only checks the order qualitatively.

## Reproduce

From this directory, run `python3 check.py` with the standard library for an offline check of hashes, coverage, monotonicity, crossing brackets and the local totalities.

Run `uv run eclipse.py --check` to recalculate both CSVs. The first run downloads about 46 MB of verified kernels into ignored `.raw/`. Omit `--check` to regenerate the tables.

Use `uv run heat.py --check` to check the extra [contact times](heat.csv) for the [temperature comparison](../catalog/sources.md). The Apollo 15 seismometer and Apollo 17 central station stand in for the nearby probes.

Use `uv run globe.py globe.json` to generate the [interactive reconstruction](https://grokagora.com/research/apollo/shadow/) or pass the path to its existing globe.json with `--check` to verify it. The player fixes the view toward Earth at 22:16 UTC and uses a sphere for the Moon. It approximates the projected Earth limb with a circle for the shading. The percentages at the three labeled stations use the conic calculation above.
