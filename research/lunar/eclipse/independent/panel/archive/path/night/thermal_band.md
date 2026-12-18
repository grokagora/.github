# Did faster cooling predict a change in the seismometer spectrum?

**The buried heat-flow probe usually cooled during the night, but the size of that drop added almost no predictive information.** At about 35 cm depth, the probe was colder than one Earth day earlier in 525 of 526 comparisons. Once we accounted for time in the night, season and drift, knowing how much it cooled reduced error by 0.07%. At another probe the error increased slightly.

We compared the ratio of 3–8 to 10–26.5 Hz power in the differences between adjacent digital readings. The [six new hourly offsets](between-plan.md) overlapped usable probe temperatures on just 17 hours from three lunar nights in April–June 1975. Those matches appear in the data table only. For the comparison we went back to [14 earlier hourly offsets](crossover.md) from 1971 through 1974. The same lunar nights have been studied repeatedly.

| Thermometer | Placement | Nights | Matched hours | Adjusted correlation with preceding drop | Error reduction |
|---|---|---:|---:|---:|---:|
| TG11A | Probe 1, 35 cm | 42 | 526 | +.059 | +0.07% |
| TC14 | Probe 1, 35 cm | 42 | 542 | −.012 | −0.18% |
| TG11B | Probe 1, 84 cm | 42 | 526 | +.018 | −0.07% |
| TG22A | Probe 2, 49 cm | 41 | 518 | −.002 | −0.27% |
| TC11 | Surface cable | 42 | 542 | +.014 | −0.34% |

For TG11A, adding the previous day's cooling changed log prediction error from .30572 to .30550. Adding the following day's cooling instead raised it to .30647. When we compared only deviations from the same night's average, the correlation with preceding cooling fell to +.045 and error increased by 0.02%. After excluding observations within 12 hours of recorded motor and thermal commands the correlation was −.014.

Absolute temperature initially looked more promising. The two 35 cm channels each had an adjusted correlation near +.16. Within individual nights that fell to +.005 for TG11A and +.017 for TC14. With quadratic drift, adding their temperatures worsened predictions by 8.6% and 7.7%, respectively. The two sensors share a probe and a search history.

## What this checks

The [NASA PDS bundle documentation](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/document/bundle_documentation.md) gives the approximate positions and distinguishes the upper and lower gradient bridges. We used the upper element of the **lower** gradient bridge on probe 2, TG22A. The archive flags frequent saturation on that probe's upper gradient and ring bridges. It also warns that subsurface thermocouples may show spurious daily changes. These sensors measured the heat-flow installation, at different depths from the exposed surface and away from the seismometer. They cannot exclude thermal effects elsewhere.

Each temperature is a six-hour median of at least three unflagged readings spanning three hours. We required estimates for the center of each seismic hour and one day on either side. The one-day differences use windows centered on those times. This is a retrospective association test. The windows can overlap and include readings after the seismic hour.

We required 180 regular ten-second blocks passing the jump screen and at least three matched hours on each side per night. Each night and each side had equal weight. The benchmark fitted a separate level per signed offset, annual sine and cosine, and linear drift. We added each temperature variable separately and compared root mean square errors for the log ratio, holding out each calendar year in turn. Negative reduction means worse performance. The within-night analysis subtracts each night's weighted mean from every variable before fitting and tests deviations only.

[Plan](thermal-band-plan.md) · [Results and controls](thermal_band.csv) · [Matched temperatures and ratios before nightly coverage cuts](thermal_band_hours.csv)

## Replay

Cache the [hourly recordings](dial.md) including the ±4-day recordings, and the [supplementary command distances](crossover_control_hours.csv). In this directory place the following [PDS split tables](https://pds-geosciences.wustl.edu/lunar/urn-nasa-pds-a15_17_hfe_concatenated/data/split/) under `.raw/` using the filenames `a15p1f1_split.tab`, `a15p1f3_split.tab`, `a15p2f2_split.tab`. The script verifies their hashes.

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B thermal_band.py --check
```
