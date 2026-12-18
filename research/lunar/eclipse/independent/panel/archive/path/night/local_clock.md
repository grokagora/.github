# Does each landing site keep the same lunar hours?

**The February rise at Apollo 15 is stronger than at Apollo 16 even when each station is measured at its own midnight.** The evidence for a February decline at Apollo 16 alone is weaker. With six-hour observations and the strictest date match, its fitted change at local midnight is close to zero.

At the hour when the Sun is lowest at Apollo 15, Apollo 16 is already 23–24 Earth hours past its own midnight. Apollo 14 still has 41–42 hours to go. We compared two schedules. One uses the same UTC window at all three sites. The other centers each measurement on the hour when the Sun reaches its lowest elevation at that site.

## The same nights under both schedules

Each entry is the fitted February change from August. The last column uses the ratio of fluctuation amplitudes, measured in digital counts, at Apollo 15 and 16. The stations have different instruments and ground conditions.

| Duration | Schedule | Nights | Apollo 14 | Apollo 15 | Apollo 16 | Apollo 15 / 16 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 24 hours | Same UTC | 27 | +16.5% | +11.8% | −5.6% | +18.4% |
| 24 hours | Local midnight | 27 | +18.0% | +11.8% | −3.4% | +15.7% |
| 6 hours | Same UTC | 16 | +2.6% | +11.2% | −7.0% | +19.6% |
| 6 hours | Local midnight | 16 | +1.8% | +11.2% | +0.1% | +11.1% |

Omitting one date at a time gives a local-midnight ratio increase of 11.5–27.4% for the 24-hour windows and 6.3–25.1% for the six-hour windows. Apollo 16 by itself ranges from −11.0% to +1.4% in the daily comparison. Moving the 24-hour local windows one Earth day earlier or later gives increases of 12.8% and 20.3% in the ratio.

Coverage matters. Requiring usable data only under the local schedule gives 31 daily and 21 six-hour comparisons. On those larger sets the Apollo 16 changes are −6.2% and −5.8%. Apollo 14 is particularly sensitive to the comparison. The differing strengths weaken an explanation based entirely on when during the lunar night the samples were taken. They cannot establish a cause.

## Method and replay

Use the 67 [Apollo 15 midnights](midnights.csv) after Apollo 16 deployment. For each station use [the existing solar geometry](dates.py) to locate the lowest Sun within four days of the reference. All 67 reference hours reproduce. Center each schedule there and also sample one day earlier and later. The local schedule compares the same lunation across stations at different UTC times.

For each duration require at least half the possible complete half-hours in all nine windows per schedule. Use the median log first-difference RMS of the full half-hour summaries. The [native comparison](transfer_calendar.csv) uses separate ten-second measurements and a different coverage rule. Both use the same underlying telemetry.

[All windows](local_clock.csv) show offsets, coverage and log readings. The [fitted changes](local_clock_scores.csv) use the February cosine evaluated at each measurement center. Ratios use the Apollo 15 time. The column labeled ratio compares Apollo 15 with the geometric mean of Apollo 14 and 16. S15/S16 is the direct comparison. The fitted percentage is 100 × (exp(2b) − 1) for the cosine coefficient b with an intercept. Tables include a separate fit with linear drift and bounds from omitting a date at a time. Later fits start in 1975 and are omitted below six nights. Each duration has its own sample, so comparing rows across durations also changes the dates.

After the [half-hour archive replay](README.md#reproduce) run from this directory.

```sh
uv run --python 3.12 --with numpy==2.5.5 --with scipy==1.18.1 --with spiceypy==8.4.0 python -B local_clock.py --check
```
