# Two opportunities to measure C024's motion

**29 and 30 December 2026 UTC at Maunakea** are a promising pair. In this forecast the object stays above 74° for both two-hour intervals and moves almost 5″ during each. The two midpoints are 56.4″ apart. Both paths were clear of strong peaks in the older Pan-STARRS images we checked. These are planning estimates. No telescope time has been requested or scheduled.

![Predicted directions of motion at Maunakea on older images of the December 29 and 30 fields](chart.png)

| UTC date | Observatory | Start–end UTC | Midpoint RA | Midpoint Dec | Two-hour motion |
| --- | --- | --- | ---: | ---: | ---: |
| 29 Dec 2026 | Subaru, T09 | 06:40–08:40 | 56.378704° | +15.340605° | 4.89″ |
| 30 Dec 2026 | Blanco, W84 | 01:30–03:30 | 56.365970° | +15.338879° | 4.81″ |
| 30 Dec 2026 | Subaru, T09 | 06:30–08:30 | 56.362635° | +15.338364° | 4.80″ |

The Blanco opportunity between the two Maunakea windows would provide an additional position from Chile, at lower elevation. These coordinates refer to the **midpoint**, in degrees, with right ascension increasing eastward. The [full ephemeris](forecast.csv) gives start, midpoint and end. The nominal one-standard-deviation axes are about 1.15″ and 0.22″ for these three intervals. The prediction is conditional on the [16 earlier positions](../../nights/forecast.py) belonging to the same body. Neither the formal ellipse nor the foreground screen accounts for every source of error.

## What to check

Several exposures spread over two hours would allow a free fit to the motion and a comparison with fixed sources. A second night would test whether the displacement between nights also agrees. A useful independent reduction would retain the calibrated times, detector solutions, centroid uncertainties, brightness and surrounding field, including any missed positions. The original OpenRSI Astronomy release gives two r-band measurements near magnitude 22.73. The brightness at these future dates is uncertain.

## How we selected the windows

We used [observatory coordinates](https://minorplanetcenter.net/iau/lists/ObsCodesF.html), Astropy’s built-in solar system ephemeris and the same planetary model as the image tests. No observation from 2021 onward entered this calculation. [predict.py](predict.py) sampled each UTC date from 16 December 2026 through 24 January 2027, from 00:00 to 16:00 every ten minutes. For each observatory and day it chose the two-hour interval with the highest minimum altitude meeting all four requirements.

- Target at least 35° above the geometric horizon.
- Sun at least 18° and Moon at least 5° below the horizon.
- Predicted endpoint separation at least 3″.
- All sampled times within that interval satisfy the altitude limits.

Of 26 site and date combinations, [15 passed the sky check](windows.csv). We chose the first consecutive Maunakea pair with minimum altitudes above 70° and no foreground flag. [sky.py](sky.py) tested a 6″ radius around the two line segments joining the start, midpoint and end in each of the [older r, i and z stacks](references.csv). It required complete pixel coverage and a maximum filtered score below 5 in all three. No local maximum qualifies as evidence for C024 in these old images. Uncataloged and moving objects may still contaminate the field. Dome restrictions, weather, pointing offsets, actual availability and the telescope's limiting magnitude require independent checks.

## Reproduction

Use the [same environment](../../README.md#reproduce-the-results) as the prior tests. The [chart](chart.py) uses 36″ square cutouts of the filtered Pan-STARRS r-band data with north up and east left. Astropy’s Earth orientation table can change future altitude predictions slightly.

```sh
python -IB predict.py --check
python -IB sky.py --fetch --check
python -B chart.py
```
