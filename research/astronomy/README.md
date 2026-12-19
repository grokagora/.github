# Can we recover the motion of 2010 WD81 in archival images?

Also in astronomy · [Which star varies beside Kepler-136?](kepler136/README.md) · [TESS measured drops at all 60 eclipse times predicted for TIC 233159149](variables/README.md).

On 3 December 2014, Pan-STARRS1 photographed the same patch of sky four times in 50 minutes. We measured **1.77 arcseconds of motion** between the first and last exposures. The [Minor Planet Center circular](https://minorplanetcenter.net/mpec/K26/K26XG2.html) gives 1.69 arcseconds for the same interval. In the three exposures listed there, the brightest local peaks fall within 0.26 arcsecond of the published positions.

2010 WD81 is a trans-Neptunian object and a dwarf planet candidate. The [account of the AI-assisted search](https://www.anthropic.com/research/new-dwarf-planet-hidden-in-public-data) connects it to TESS TNO-2 in an [independent survey of TESS images](https://arxiv.org/abs/2611.18452). Its estimated size depends on how much sunlight it reflects. The search did not establish the existence of Planet Nine.

## What the camera recorded

Each row shows the strongest peak in the same patch of sky. Coordinates are zero-based pixels in the archive cutout. The x coordinate increases roughly westward. The offset is the separation from the published position, using the local scale of 0.25 arcsecond per pixel.

| Exposure ID suffix | Minutes elapsed | Peak x | Peak y | Peak score | Offset in arcseconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| 56994_39566 | 0.00 | 47.73 | 51.23 | 1.5909 | 0.126 |
| 56994_40719 | 16.60 | 50.41 | 51.01 | 1.4486 | 0.250 |
| 56994_41885 | 33.39 | 52.72 | 50.13 | 0.6035 | Unlisted |
| 56994_43042 | 50.05 | 54.78 | 50.72 | 1.3592 | 0.218 |

Ten earlier exposures of this sky position gave peak scores between 0.34 and 0.65. Four other earlier exposures lacked usable coverage in the search window. The three published exposures all scored above 1.35. The extra exposure at 33 minutes has a peak along the path, but its score overlaps the older controls. We count no additional detection.

We chose the date and field from the published astrometry and examined the images while developing the method. The peak search uses the same fixed window in every image and takes no individual predicted positions as input. The three comparison positions come from those same exposures. This is a targeted remeasurement of known data. It provides no independent discovery, orbit determination or survey-wide false alarm rate.

## Reproduce the result

Run from the repository root with Python 3.12. The first command works offline. It finds the peaks again in the saved [score maps](maps.csv), projects the published coordinates and checks the [measurement table](measurements.csv). The second command uses curl to fetch the public FITS cutouts and verifies both files from the original pixels.

```sh
python3.12 -I research/astronomy/run.py
python3.12 -I research/astronomy/run.py --archive
```

[The script](run.py) reports a mismatch if the archive or measurements change. Add `--write` to replace the measurement table, or `--archive --write` to regenerate both files. The archive run keeps the raw images in memory only.

## Data and method

We used [Pan-STARRS1 DR2](https://outerspace.stsci.edu/spaces/PANSTARRS/overview) single-exposure i-band images from the Mikulski Archive for Space Telescopes, retrieved on 15 December 2026. The [archive query](https://ps1images.stsci.edu/cgi-bin/ps1filenames.py?ra=74.372775&dec=38.88736111&filters=i&type=warp) returned 18 exposures in skycell 2100.076. Each `stamp` is the modified Julian date suffix in the [warp image](https://outerspace.stsci.edu/spaces/PANSTARRS/pages/298812337/PS1%2BWarp%2BImages) filename. These images already share a common sky grid.

1. Fetch 100 × 100 pixels centered on right ascension 74.372775° and declination +38.88736111°. Verify the tangent-plane projection and pixel grid against the FITS headers.
2. Subtract the median of the finite pixels in each cutout. Divide by 1.4826 times their median absolute deviation. This puts each exposure on a comparable background scale.
3. At each pixel from 40 through 60 on both axes, take a weighted mean over an 11 × 11 Gaussian kernel with a standard deviation of 1.8 pixels. Discard positions with less than 90% of the kernel weight on finite data. Blank entries mark discarded positions. Scores measure smoothed brightness in units of the original pixel scatter. They have no direct statistical significance.
4. Save scores to four decimals and find each map's highest value. Refine each axis with a three-point parabola when both neighbors exist. Convert the circular's F51 observations to the same grid and compare the positions. Estimate elapsed time from the exposure filenames and displacement from the two endpoints.
