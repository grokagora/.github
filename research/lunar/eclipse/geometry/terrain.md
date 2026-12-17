# When does sunlight first clear the terrain?

The [139 predicted dawns](terrain.csv) cover 1 January 1974 through 30 September 1977 at the Apollo 14, 15 and 16 passive seismic experiments. The calculations use solar geometry and lunar elevations alone. We specified the primary terrain settings before comparing predictions with seismic scores.

| Site | Dawns | Median delay after radial sunrise | Full range | Distance to blocking ridge |
| --- | ---: | ---: | ---: | ---: |
| Apollo 14 | 47 | 5.16 h | 5.02–5.22 h | 2.84 km |
| Apollo 15 | 46 | 15.66 h | 15.52–16.19 h | 25.65–26.75 km |
| Apollo 16 | 46 | 1.74 h | 1.54–2.00 h | 14.24–22.02 km |

Radial sunrise means the solar **center** crosses a level plane normal to the station’s radius vector. Flat-limb time is when the Sun’s upper edge would first appear above that plane. Terrain first light is when **any part of the solar disk** first reaches open sky above the mapped skyline. The three times are separate columns in UTC at the Moon. The delay uses the rounded radial-center reference. A station can still be shaded by equipment or rocks below map resolution. Material elsewhere can warm at different times.

## Elevations and visibility

The [SLDEM2015 archive](https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/) combines lunar laser altimetry and Kaguya terrain-camera stereo imagery. We use the pixel-registered V2.0 float images, 512 pixels per degree (about 59 m at the equator), in the mean Earth/polar axis frame of DE421. Each 15,360 by 23,040 image is north-first with east-positive longitude. Each little-endian 32-bit sample gives height in kilometers relative to a 1,737.4 km radius. [sldem.py](sldem.py) records exact zero-based crop bounds, image crop digests and complete label digests. It requests byte ranges from the IMG files corresponding to these labels.

* [Apollo 14 · 30° S–0°, 315–360° E](https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/SLDEM2015_512_30S_00S_315_360_FLOAT.LBL)
* [Apollo 15 · 0–30° N, 0–45° E](https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/SLDEM2015_512_00N_30N_000_045_FLOAT.LBL)
* [Apollo 16 · 30° S–0°, 0–45° E](https://imbrium.mit.edu/DATA/SLDEM2015/TILES/FLOAT_IMG/SLDEM2015_512_30S_00S_000_045_FLOAT.LBL)

Use the PSE latitude and longitude and the five pinned SPICE kernels from the project’s geometry module. Set the observer at bilinearly interpolated DEM height with zero added height. These heights differ from the published site heights by +1.32, +0.50 and +0.35 m respectively. Trace great-circle rays from 60 m to 150 km every 15 m, with elevations bilinearly interpolated between pixel centers. Azimuths increase eastward from north by 0.01° from 86° through 94° at Apollo 14 and 16, and through 97° at Apollo 15.

For a point at central angle θ and radius r, its tangent-plane distance is r sin θ and height relative to the station is r cos θ minus the station radius. The highest angle above the tangent along each ray defines the [skyline](crests.csv). The [July 1975 sections](sections.json) retain the angular crest and highest terrain point along that azimuth. Each pair is horizontal distance and height in meters, with the station at the origin. The CSV range in kilometers is a surface arc, so use the JSON crest coordinates for plotting.

SPKCPO supplies the Sun’s direction and distance using converged light time, no stellar aberration, in MOON_ME_DE440_ME421 at reception. The half-angle of the disk is arcsin(solar radius / distance). At each sampled azimuth within 0.35° of the Sun we compute the closest open-sky direction to its center subject to the skyline. The script checks that the entire disk is bracketed. Starting at flat-limb time, evaluate every two minutes and refine the first angular contact with Brent’s method. Solar azimuth and the point of first contact can differ.

## What the precision means

[Validation](validate_terrain.py) repeated the search at 15-second steps and checked each ridge point as a Cartesian ray against the Sun in J2000. All 139 crossings agreed to the nearest second. This checks the arithmetic. Physical uncertainty is larger.

[NASA’s product description](https://ode.rsl.wustl.edu/moon/pagehelp/Content/Missions_Instruments/LRO/LOLA/SLDEM.htm) gives typical vertical accuracy of about 3–4 m. The [sensitivity checks](sensitivity.csv) change one assumption at a time. These shifts are illustrative, without probability bounds.

| Largest absolute change | Apollo 14 | Apollo 15 | Apollo 16 |
| --- | ---: | ---: | ---: |
| Halve azimuth and range step | 39 s | 6 s | 5 s |
| Ignore terrain inside 500 m | 0 s | 0 s | 0 s |
| Raise observer 1 m | 2.4 min | 0.3 min | 0.5 min |
| Shift terrain heights beyond 500 m by ±4 m | 9.6 min | 1.3 min | 4.6 min |
| Move the station 30 m north, south, east or west | 5.7 min | 2.4 min | 2.3 min |

## Independent check near the instruments

We separately checked the [LROC narrow-angle camera](https://data.lroc.im-ldi.com/lroc/rdr_product_select) digital terrain models. Their 2 m postings resolve some nearby terrain missing from the regional model. The PDS images are v1.9 equirectangular, east-positive, planetocentric, little-endian float elevations in meters. [nac.py](nac.py) uses the attached PDS projection metadata and reads a 161-row strip around each PSE. It pins the first 16 KiB and the strip by SHA-256. The product pages list the following quality metrics.

| Model | Image ID | Relative LE | LOLA RMS | Minimum clearance |
| --- | --- | ---: | ---: | ---: |
| [Apollo 14](https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO14) | NAC_DTM_APOLLO14_E034S3425 | 0.76 | 0.76 | 1.58° |
| [Apollo 15](https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO15) | NAC_DTM_APOLLO15_E261N0036 | 1.06 | 1.74 | 4.98° |
| [Apollo 16](https://data.lroc.im-ldi.com/lroc/view_rdr/NAC_DTM_APOLLO16) | NAC_DTM_APOLLO16_E091S0155 | 0.88 | 1.02 | 0.41° |

We used each local model’s own observer elevation and sampled from 2 through 750 m in 1 m steps at every primary azimuth. The [highest nearby angles](nac.csv) fell below the regional skyline at all 2,703 azimuths. Clearance means the smallest difference between the two profiles. This check leaves the primary predictions unchanged. It does not cover individual rocks, the station itself or errors shared by the maps.

## Reproduction

Run from this directory. The horizon calculation requires the pinned geometry kernels. Use `uv run eclipse.py --check` first to obtain them. The initial terrain run fetches strips with curl. Later runs use the local .raw cache.

~~~sh
uv run horizon.py --check
uv run terrain.py --check
uv run sensitivity.py --check
uv run validate_terrain.py
uv run nac.py --check
uv run sections.py --check
~~~

Omit `--check` to rewrite the derived files. SHA-256 of the primary CSV is `0e3fd1b7dac560faab3e7bcfd35afe0318842bf9615bdceeacb7114d4f5b0e12`.

## Historical comparison at Apollo 14

On April 4, 1971 two solar-cell channels at Apollo 14 registered sunlight at 21:44 GMT according to the [April 8 status report, PDF page 93](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=93). The solar center crossed the radial horizon at 16:11 UTC. Applying the same terrain model at the seismometer coordinates gives 21:24 for first light, about 20 minutes before the reported signal.

The [March 6 report, PDF page 58](https://www.lpi.usra.edu/lunar/ALSEP/pdf/Apollo_Lunar_Surface_Experiments_Package_Status_Reports_1971.pdf#page=58) gives 08:12 GMT. The model gives 08:08 UTC, following a 02:57 radial sunrise. That report also used the seismometer, so only the April comparison supplies a purely non-seismic timing estimate here. The instruments occupy different points in the deployment and may have different response thresholds. These historical examples informed our interpretation. Neither entered the 1975–77 timing test. Run `uv run solar_cells.py` to reproduce them.

## The view toward the east

[Cross sections](sections.json) show the rays for the first July 1975 dawn at each site. At Apollo 15 the first part of the solar disk cleared the skyline at 14:12:33 UTC on July 16. The Sun's center had crossed the smooth horizon at 22:10:36 UTC the previous evening. The blocking point lay about 25.65 km from the seismometer at azimuth 94.97°, just south of east. This is a ridge of the lunar Apennines, near the area the astronauts called the [Swann Range](https://apollojournals.org/alsj/a15/a15BigRockMtn.html). The historical names are informal. We do not assign the crest to a particular summit.
