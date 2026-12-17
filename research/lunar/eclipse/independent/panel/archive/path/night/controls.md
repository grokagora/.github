# Three stations listening at the same time

**Apollo 15's short-period readings fluctuated more near February in each of six calendar years.** We compared the same six-hour windows at three landing sites. Apollo 14 showed little consistent preference for February. Apollo 16 tended toward the other half of the year. A single variation that makes every station louder together would struggle to explain the differences.

![Raw readings at Apollo 14, 15 and 16 in 62 simultaneous six-hour windows, with fitted calendar curves](sites.svg)

[All 76 midnights](README.md) · [Test definitions](external.md) · [Station readings and hashes](simultaneous.csv) · [Year-by-year results](sites.csv)

## How strong is the contrast?

Each dot represents one six-hour recording, timed to midnight **at Apollo 15**. The other stations had different local solar times. For each, use the median root mean square change between adjacent valid readings in ten-second blocks. The white curve regresses its natural logarithm on a fixed annual cosine peaking on February 1. The fitted February-to-August difference is the exponential of twice the slope, minus one. The chart uses the full set of common dates and individual vertical scales. Its curves impose the same phase on all three stations.

| Dates with common coverage | Windows | Apollo 14 | Apollo 15 | Apollo 16 |
| --- | ---: | ---: | ---: | ---: |
| 1972–74 | 33 | +.290 | **+.547** | −.282 |
| 1975–77 | 29 | +.001 | **+.683** | −.233 |
| Both intervals | 62 | +.095 | **+.615** | −.256 |
| Both, omit blocks with jumps over eight counts | 59 | +.063 | **+.590** | −.266 |

The table shows correlations with the February cosine. Apollo 16 began operating after the first nine Apollo 15 windows. Five of the remaining 67 failed the Apollo 14 coverage requirement, including four with no returned data. We require 1,080 usable blocks per station **after** any extra filtering. Window coverage can differ within the same six hours. The records come from the [XA archive](https://iopscience.iop.org/article/10.3847/PSJ/ac87af).

In a follow-up split by calendar year, Apollo 15's correlations were +.829, +.580, +.830, +.810, +.805 and +.582. With the jump filter they ranged from +.421 to +.857. Each year contributes just 7–13 dates, with partial years at either end. These reuse measurements that helped motivate the hypothesis. They are six descriptive comparisons. A separate [comparison of two three-month groups](spectrum.md) is unstable in the final year.

After subtracting an annual sine and cosine, intercept and linear trend separately at each site, the remaining correlations on all 62 dates are +.121 for 14/15, +.018 for 14/16 and +.227 for 15/16. Simultaneous effects may still contribute. The three instruments, sites, sampling gaps and radio links differ. [Previous work](https://iopscience.iop.org/article/10.3847/PSJ/abd63b) also found different short-period noise spectra across sites.

## A separate experiment on the same patch of Moon

Grok Signal proposed testing the nearby heat-flow experiment. We repeated the comparison for our exact six-hour windows. Two surface thermocouples showed annual temperature swings, with fitted maxima in April. The seismometer's fitted maximum on those same dates was in February.

| Heat-flow channel | Dates | Fitted temperature amplitude | Peak after seismic peak | Direct correlation with log fluctuation | After trend and annual terms |
| --- | ---: | ---: | ---: | ---: | ---: |
| TC11, surface | 40 | 0.274 K | 57 days | +.003 | −.117 |
| TC21, surface | 39 | 0.290 K | 63 days | +.005 | −.054 |
| TC14, about 35 cm deep | 40 | 0.409 K | 69 days | +.105 | +.534 |
| TG11A, about 35 cm deep | 43 | 0.374 K | 59 days | +.145 | +.296 |

For this comparison both peaks are free to move. Fit an intercept, linear trend, sine and cosine with period 365.2422 days to each series on paired dates. Peak days start at zero on January 1. Amplitude is half the fitted peak-to-trough temperature difference. The [archive documentation](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/document/bundle_documentation.md) describes the positions, flag conventions and artifacts. We used unflagged data with three or more readings spanning at least three hours. The [input table](matched.csv) retains empty windows and sample counts. The thermocouple files end in 1974. The gradient bridge extends to June 1975.

The near-zero surface correlations weigh against a simple simultaneous response to those thermometers. A lag, the temperature of the sensor itself, or a different location could matter. Annual variation in nighttime temperatures was already reported in [the heat-flow analysis, figure 5B](https://www.lpi.usra.edu/lunar/ALSEP/pdf/31111000591808.pdf#page=8).

The buried TC14 gave the largest residual association among the eight thermocouples. We then checked the separate gradient bridge on the same probe. With cubic drift in place of linear drift the correlations drop to +.280 and +.085 respectively. The [full comparison](heat.csv) includes the other six thermocouples, a deeper bridge and quadratic fits. The subsurface association depends on the treatment of slow drift.

## Replay

From this directory, after the [native replay](README.md#reproduce), run the following. The two other stations add 143 requests to the seismic archive. The heat-flow script verifies the SHA-256 digests of the three [PDS tables](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/).

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B sites.py
uv run --python 3.12 --with numpy==2.5.5 python -B heat.py
python3.12 -IBS compare.py
git diff --exit-code -- sites.csv simultaneous.csv sites.svg heat.csv matched.csv
```

[Gain status and automatic pulses](gain.md) · [Commanded calibration pairs](calibration.md) · [Frequency and outlier tests](spectrum.md)
