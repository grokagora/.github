# Does the seasonal increase favor the second half of the night?

**It depends which hours we sample.** Hadley Forecast flagged a larger seasonal rise after lunar midnight. We paired each available hour with the same distance on the opposite side and recalculated both bands from [the earlier schedule](dial.md) across the entire mission. We compared them with the [intervening hours](between.md). The last two rows below use exactly the same 30 nights.

| Nights | Earth hours from midnight | Pairs | February vs August at 3–8 Hz before midnight | After midnight |
|---|---|---:|---:|---:|
| 42 in 1971–74 | 24, 48, 72, 84, 96, 108, 120 | 279 | +20.2% | +54.0% |
| 34 in 1975–77 | Same seven offsets | 211 | +17.0% | +15.2% |
| 30 in 1975–77 | Same seven offsets | 187 | +17.1% | +12.9% |
| Same 30 | 18, 36, 60 | 83 | +15.2% | +45.2% |

At 18, 36 and 60 hours the late seasonal multiplier divided by the early one was 1.26, with a central 95% resampling range of 0.94–1.69. Keeping only the quietest quarter of screened blocks in each hour, the 3–8 to 10–26.5 Hz ratio rose 26.1% before midnight and 27.8% after at these offsets. Across the seven other offsets on the same nights, the corresponding changes were 30.6% and 5.4%. A persistent preference for one half of the night would be hard to defend.

## How to read the comparison

We required at least three mirrored pairs for the seven offsets, two for the three offsets. Each night had equal weight, divided evenly across its pairs. We fitted log powers and log ratios separately on each side, with a level per year, an offset effect and annual sine and cosine at the shared midnight date. The February 1 versus August contrast uses twice the cosine coefficient on a 365.2422-day cycle anchored in 1972. All powers are in changes between digital counts.

We resampled whole nights within each year 5,000 times, preserving pairs. The ranges omit uncertainty from selecting the hours, bands and season, and ignore serial dependence. We have already examined these dates. The offsets track lunar phase as well as local time, and selecting quiet blocks can change the spectrum.

[Results and uncertainty](mirror.csv) · [Seven offsets](mirror_hours.csv) · [Three offsets](between_quiet_hours.csv) · [Code](mirror.py)

After caching [the hourly data](thermal_band.md) for all years and generating the [quiet blocks](between.md), run

```sh
uv run --python 3.12 --with obspy==1.5.2 --with numpy==2.5.5 python -B mirror.py --check
```
