# Testing the magnetic directions against flight commands

The [reconstructed direction A](continuity.md) dominates both edges of the August 1 gap. The previous day's flight commands provide a way to ask which sensor it might represent. **The evidence points toward instrument Z by elimination.** That is a provisional assignment of a measurement axis. The axes of the booms differ from the X, Y and Z columns of the corrected magnetic archive.

## Selecting one sensor

According to [the A2 handbook, pp. 5-31–32](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=82), activation initializes the offset address to neutral. The first 125 command selects X, and 124 changes the offset on the selected axis. The [July 31 receipts](ranges.csv) show one 125 at 20:14:18 UTC, six 124 commands, then another 125 at 20:20:28.

Use the [August 1 step vectors](basis.csv) without refitting. Project successive changes from the [full-rate archive](field.md) within ten seconds of each receipt. The largest absolute single step in each component is shown in units of those vectors.

| UTC on July 31 | A | B | C |
| --- | ---: | ---: | ---: |
| 20:15:03.551 | 8.02 | 64.51 | 3.99 |
| 20:15:53.058 | 6.01 | 63.07 | 1.99 |
| 20:17:28.450 | 2.01 | 392.18 | 1.04 |
| 20:18:23.390 | 2.01 | 63.55 | 1.03 |
| 20:19:08.671 | 3.03 | 63.52 | 1.99 |
| 20:19:53.347 | 1.05 | 64.03 | 1.03 |

All six single-axis commands coincide with large excursions in B. Some excursions start as much as 4.23 seconds before command receipt. The largest comes at the third recorded step, while a simple progression from zero predicts the largest offset change at step four. Correction timing, a missing command or an uncertain starting state could matter. We use the alignment of the components, without inferring the absolute offset from these amplitudes.

## An independent check of the order

The [flip procedure](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=140) describes roughly 160 seconds of calibration followed by three ten-second operations. [Drawing 9.1](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000675122.pdf#page=142) shows X first, Y second, Z last. Command 131 was accepted at 23:06:02.942. For each expected start use a ±5 s window and report the change with the largest length in step coordinates, excluding gaps.

| Seconds after 131 | A | B | C |
| ---: | ---: | ---: | ---: |
| 158.181 | −1.00 | −65.04 | 0.00 |
| 168.142 | −0.02 | 1.00 | −32.98 |
| 177.802 | 3.99 | −1.00 | 0.01 |

The first response favors B for X. The second favors C for Y. Two missing vectors immediately follow the much smaller third change. The remaining assignment of A to Z depends on the first two identifications and a one-to-one mapping. These are exploratory checks of a corrected product. Neither establishes the absolute sensor reading, a saturation threshold, an astronaut's location or what occurred during the gap the next day.

## Comparing the directions with the physical layout

The [instrument team's description](https://repository.hou.usra.edu/server/api/core/bitstreams/b740ff5b-c0ea-404d-b4be-2171086d691f/content#page=4) illustrates the Apollo 16 instrument and gives the geometry of the network. Three orthogonal booms rise approximately 35° above the horizontal. Z aims east, X approximately northwest and Y completes the right-handed system. In the ideal symmetric layout the azimuths are 90°, 330° and 210° respectively.

Using the [archive convention](https://pds-geosciences.wustl.edu/Lunar/urn-nasa-pds-apollodoc/document_common/catalog_lunar_mission_data_at_nssdc.pdf#page=125) of up, east and north, the horizontal azimuth of each positive step is atan2(dy, dz) clockwise from north. A gives 90.49°, B 328.58° and C 209.41°. This supports the same mapping as the commands. The apparent elevations are 33.74°, 33.59° and 32.41°. The steps are estimates from converted, rounded data and do not measure the alignment to hundredths of a degree. A strong change along the east-facing sensor axis cannot tell us which side of that sensor the source occupied.

The [deployment report](https://apollojournals.org/alsj/a15/a15.alsepdep.html#1250403) describes alignment within a degree of the nominal direction. The [mission report](https://apollojournals.org/alsj/a15/a15mr-4.htm) places the magnetometer west-northwest of the central station. The apparent step directions are several degrees from mutual orthogonality. The boom assignment is approximate.

Run `uv run --python 3.12 --with numpy==2.5.5 python -B offset_check.py` from this folder after [the continuity replay](continuity.md#replay).
